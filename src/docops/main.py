from contextlib import asynccontextmanager
from datetime import datetime
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, UploadFile
from pydantic import BaseModel, ConfigDict, ValidationError
from sqlalchemy import select, text
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from docops.db import Base, engine, get_session
from docops.invoices import Invoice, StoredInvoice
from docops.extraction import NotAnInvoiceError, extract_invoice
from docops.embeddings import embed_text
from docops.models import ChunkRow, DocumentRow, InvoiceRow


@asynccontextmanager
async def lifespan(app: FastAPI):
    with engine.begin() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
    Base.metadata.create_all(engine)
    yield


app = FastAPI(title="DocOps", lifespan=lifespan)

SessionDep = Annotated[Session, Depends(get_session)]


class DocumentIn(BaseModel):
    title: str
    content: str


class Document(DocumentIn):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime


class SearchResult(BaseModel):
    document_id: int
    title: str
    text: str
    distance: float


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/documents", status_code=201)
def create_document(payload: DocumentIn, session: SessionDep) -> Document:
    row = DocumentRow(**payload.model_dump())
    session.add(row)
    session.flush()
    session.add(
        ChunkRow(
            document_id=row.id,
            text=row.content,
            embedding=embed_text(f"{row.title}\n{row.content}"),
        )
    )
    session.commit()
    session.refresh(row)
    return Document.model_validate(row)


@app.get("/documents")
def list_documents(session: SessionDep) -> list[Document]:
    rows = session.scalars(select(DocumentRow).order_by(DocumentRow.id)).all()
    return [Document.model_validate(row) for row in rows]


@app.get("/documents/{document_id}")
def get_document(document_id: int, session: SessionDep) -> Document:
    row = session.get(DocumentRow, document_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return Document.model_validate(row)


@app.delete("/documents/{document_id}", status_code=204)
def delete_document(document_id: int, session: SessionDep) -> None:
    row = session.get(DocumentRow, document_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Document not found")
    session.delete(row)
    session.commit()


@app.post("/invoices/extract")
def extract_invoice_enpoind(file: UploadFile) -> Invoice:
    data = file.file.read()
    try:
        return extract_invoice(data, file.content_type or "")
    except NotAnInvoiceError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except ValidationError as e:
        raise HTTPException(
            status_code=422, detail=e.errors(include_url=False, include_context=False)
        )
    except ValueError as e:
        raise HTTPException(status_code=415, detail=str(e))


@app.post("/invoices", status_code=201)
def save_invoice(payload: Invoice, session: SessionDep) -> StoredInvoice:
    row = InvoiceRow(
        **payload.model_dump(exclude={"items"}),
        items=payload.model_dump(mode="json")["items"],
    )
    session.add(row)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(status_code=409, detail="Faktura je vec sacuvana")
    session.refresh(row)
    return StoredInvoice.model_validate(row)


@app.get("/invoices")
def list_invoices(session: SessionDep) -> list[StoredInvoice]:
    rows = session.scalars(select(InvoiceRow).order_by(InvoiceRow.id)).all()
    return [StoredInvoice.model_validate(r) for r in rows]


@app.get("/invoices/{invoice_id}")
def get_invoice(invoice_id: int, session: SessionDep) -> StoredInvoice:
    row = session.get(InvoiceRow, invoice_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Faktura nije pronađena")
    return StoredInvoice.model_validate(row)


@app.get("/search")
def search(q: str, session: SessionDep, limit: int = 5) -> list[SearchResult]:
    query_vector = embed_text(q)
    distance = ChunkRow.embedding.cosine_distance(query_vector).label("distance")
    stmt = (
        select(ChunkRow, DocumentRow.title, distance)
        .join(DocumentRow, DocumentRow.id == ChunkRow.document_id)
        .order_by(distance)
        .limit(limit)
    )
    return [
        SearchResult(
            document_id=chunk.document_id,
            title=title,
            text=chunk.text,
            distance=dist,
        )
        for chunk, title, dist in session.execute(stmt).all()
    ]
