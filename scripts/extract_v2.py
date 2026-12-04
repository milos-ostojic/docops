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

client = Anthropic(api_key=settings.anthropic_api_key)

response = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=2000,
    system="Izvuci podatke sa fakture pomoću alata save_invoice.",
    tools=[
        {
            "name": "save_invoice",
            "description": "Sačuvaj podatke izvučene sa fakture.",
            "input_schema": Invoice.model_json_schema(),
        }
    ],
    tool_choice={"type": "tool", "name": "save_invoice"},
    messages=[{"role": "user", "content": INVOICE_TEXT}],
)

print("STOP REASON:", response.stop_reason)

tool_block = next(b for b in response.content if b.type == "tool_use")
print("ARGUMENTI:", tool_block.input)

invoice = Invoice.model_validate(tool_block.input)
print("---")
print(invoice)
