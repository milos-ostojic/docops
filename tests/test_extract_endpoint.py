import docops.main
from docops.extraction import NotAnInvoiceError
from docops.invoices import Invoice

VALID_INVOICE = {
    "supplier_name": "Biro Centar d.o.o.",
    "invoice_number": "2026-0142",
    "issue_date": "2026-11-15",
    "currency": "RSD",
    "items": [
        {
            "description": "Papir",
            "quantity": 10,
            "unit_price": 450,
            "vat_rate": 20,
            "total": 4500,
        },
        {
            "description": "Toner",
            "quantity": 2,
            "unit_price": 3200,
            "vat_rate": 20,
            "total": 6400,
        },
    ],
    "total_without_vat": "10900.00",
    "vat_amount": "2180.00",
    "total_with_vat": "13080.00",
}

PDF_FILE = {"file": ("faktura.pdf", b"%PDF-fake", "application/pdf")}


def fake_extract_ok(data: bytes, media_type: str) -> Invoice:
    return Invoice.model_validate(VALID_INVOICE)


def fake_extract_bad(data: bytes, media_type: str) -> Invoice:
    return Invoice.model_validate({**VALID_INVOICE, "total_with_vat": "<UNKNOWN>"})


def fake_extract_not_invoice(data: bytes, media_type: str) -> Invoice:
    raise NotAnInvoiceError("Dokument nije faktura")


def test_extract_returns_invoice(client, monkeypatch):
    monkeypatch.setattr(docops.main, "extract_invoice", fake_extract_ok)
    r = client.post("/invoices/extract", files=PDF_FILE)
    assert r.status_code == 200
    assert r.json()["invoice_number"] == "2026-0142"


def test_extract_invalid_data_returns_422(client, monkeypatch):
    monkeypatch.setattr(docops.main, "extract_invoice", fake_extract_bad)
    r = client.post("/invoices/extract", files=PDF_FILE)
    assert r.status_code == 422
    assert r.json()["detail"][0]["loc"] == ["total_with_vat"]


def test_extract_unsupported_type_returns_415(client):
    r = client.post(
        "/invoices/extract", files={"file": ("notes.txt", b"hello", "text/plain")}
    )
    assert r.status_code == 415


def test_extract_not_invoice_returns_422(client, monkeypatch):
    monkeypatch.setattr(docops.main, "extract_invoice", fake_extract_not_invoice)
    r = client.post("/invoices/extract", files=PDF_FILE)
    assert r.status_code == 422
    assert r.json()["detail"] == "Dokument nije faktura"
