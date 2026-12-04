import json

from anthropic import Anthropic

from docops.config import settings
from docops.invoices import Invoice

INVOICE_TEXT = """
FAKTURA br. 2026-0142
Datum izdavanja: 15.11.2026.
Dobavljač: Biro Centar d.o.o., PIB 109876543
Kupac: DocOps Test d.o.o.

Stavke:
1. Kancelarijski papir A4, 10 kom x 450,00 RSD = 4.500,00 RSD (PDV 20%)
2. Toner HP 85A, 2 kom x 3.200,00 RSD = 6.400,00 RSD (PDV 20%)
3. Knjiga "Osnove računovodstva", 1 kom x 1.800,00 RSD = 1.800,00 RSD (PDV 10%)

Osnovica: 12.700,00 RSD
PDV: 2.360,00 RSD
Ukupno za plaćanje: 15.060,00 RSD
"""

schema = json.dumps(Invoice.model_json_schema(), ensure_ascii=False)

client = Anthropic(api_key=settings.anthropic_api_key)

response = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=2000,
    system=f"Izvuci podatke sa fakture. Vrati JSON koji odgovara ovoj šemi: {schema}",
    messages=[{"role": "user", "content": INVOICE_TEXT}],
)

text = next(b.text for b in response.content if b.type == "text")
print("SIROVI ODGOVOR:")
print(text)
print("---")

invoice = Invoice.model_validate_json(text)
print(invoice)
