from datetime import datetime, date
from decimal import Decimal

from sqlalchemy import DateTime, String, Text, func, UniqueConstraint, Numeric
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from docops.db import Base


class DocumentRow(Base):
    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(255))
    content: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class InvoiceRow(Base):
    __tablename__ = "invoices"
    __table_args__ = (
        UniqueConstraint(
            "supplier_tax_id", "invoice_number", name="uq_invoice_supplier_number"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    supplier_name: Mapped[str] = mapped_column(String(255))
    supplier_tax_id: Mapped[str | None] = mapped_column(String(20))
    invoice_number: Mapped[str] = mapped_column(String(100))
    issue_date: Mapped[date]
    currency: Mapped[str] = mapped_column(String(3))
    items: Mapped[list[dict]] = mapped_column(JSONB)
    total_without_vat: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    vat_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    total_with_vat: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
