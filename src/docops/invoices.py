from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, Field, model_validator, ConfigDict


class InvoiceItem(BaseModel):
    description: str
    quantity: Decimal
    unit_price: Decimal = Field(description="Cena po jedinici bez PDV-a")
    vat_rate: Decimal = Field(description="Stopa PDV-a u procentima, npr. 20")
    total: Decimal = Field(description="Ukupno za stavku bez PDV-a")

    @model_validator(mode="after")
    def check_line_total(self) -> "InvoiceItem":
        expected = self.quantity * self.unit_price
        tolerance = Decimal("0.005") * abs(self.quantity) + Decimal("0.01")
        if abs(expected - self.total) > tolerance:
            raise ValueError(
                f"{self.quantity} x {self.unit_price} = {expected},"
                f"a na fakturi pise {self.total},"
            )
        return self


class Invoice(BaseModel):
    supplier_name: str
    supplier_tax_id: str | None = Field(default=None, description="PIB dobavljača")
    invoice_number: str
    issue_date: date
    currency: str = Field(description="ISO kod valute, npr. RSD ili EUR")
    items: list[InvoiceItem]
    total_without_vat: Decimal
    vat_amount: Decimal
    total_with_vat: Decimal

    @model_validator(mode="after")
    def check_total(self) -> "Invoice":
        items_sum = sum((item.total for item in self.items), Decimal("0"))
        if items_sum != self.total_without_vat:
            raise ValueError(
                f"Zbir stavki {items_sum} != osnovica {self.total_without_vat}"
            )
        if self.total_without_vat + self.vat_amount != self.total_with_vat:
            raise ValueError("Osnovica + PDV != ukupno za plaćanje")
        return self


class ExtractionResults(BaseModel):
    is_invoice: bool = Field(
        description="Da li je dokument faktura. false ako je ugovor, ponuda, slika ili nešto drugo."
    )
    invoice: Invoice | None = Field(
        default=None,
        description="Podaci sa fakture. Izostavi ako dokument nije faktura.",
    )


class StoredInvoice(Invoice):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
