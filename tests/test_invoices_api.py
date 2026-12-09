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


def test_save_invoice_returns_201(client):
    r = client.post("/invoices", json=VALID)
    assert r.status_code == 201
    body = r.json()
    assert "id" in body
    assert body["invoice_number"] == "2026-0142"


def test_list_invoices(client):
    client.post("/invoices", json=VALID)
    r = client.get("/invoices")
    assert r.status_code == 200
    assert len(r.json()) == 1


def test_save_duplicate_returns_409(client):
    first = client.post("/invoices", json=VALID)
    assert first.status_code == 201

    second = client.post("/invoices", json=VALID)
    assert second.status_code == 409
    assert second.json()["detail"] == "Faktura je vec sacuvana"


def test_save_invalid_totals_returns_422(client):
    data = {**VALID, "total_with_vat": "140000"}
    r = client.post("/invoices", json=data)
    assert r.status_code == 422


def test_get_invoice_returns_200(client):
    r = client.post("/invoices", json=VALID)
    invoice_id = r.json()["id"]

    invoice = client.get(f"/invoices/{invoice_id}")
    assert invoice.status_code == 200
    assert invoice.json()["invoice_number"] == "2026-0142"


def test_get_invoice_returns_404(client):

    r = client.get(f"/invoices/9999")
    assert r.status_code == 404
    assert r.json()["detail"] == "Faktura nije pronađena"
