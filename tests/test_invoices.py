import pytest
from pydantic import ValidationError

from decimal import Decimal
from docops.invoices import Invoice, InvoiceItem


VALID = {
    "supplier_name": "Biro Centar d.o.o.",
    "invoice_number": "2026-0142",
    "issue_date": "2026-11-15",
    "currency": "RSD",
    "supplier_tax_id": "109876543",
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


def test_valid_invoice():
    invoice = Invoice.model_validate(VALID)
    assert invoice.total_with_vat == 13080


def test_items_do_not_match_total():
    data = {**VALID, "total_without_vat": "99999.00"}
    with pytest.raises(ValidationError):
        Invoice.model_validate(data)


def test_vat_does_not_match_total():
    data = {**VALID, "vat_amount": "1.00"}
    with pytest.raises(ValidationError):
        Invoice.model_validate(data)


def test_line_total_rounding_is_accepted():
    item = InvoiceItem.model_validate(
        {
            "description": "Usluge implementacije",
            "quantity": 17,
            "unit_price": "69241.10",
            "vat_rate": 0,
            "total": "1177098.73",
        }
    )
    assert item.total == Decimal("1177098.73")


def test_line_total_wrong_is_rejected():
    data = {
        "description": "Usluge implementacije",
        "quantity": 17,
        "unit_price": "69241.10",
        "vat_rate": 0,
        "total": "1200000.00",
    }
    with pytest.raises(ValidationError):
        InvoiceItem.model_validate(data)
