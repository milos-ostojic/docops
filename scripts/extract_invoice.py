import sys
from pathlib import Path

from pydantic import ValidationError

from docops.extraction import NotAnInvoiceError, extract_invoice


MEDIA_TYPES = {
    ".pdf": "application/pdf",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
}

if len(sys.argv) < 2:
    print("Upotreba: uv run python scripts/extract_v3.py <putanja-do-fakture>")
    sys.exit(1)

path = Path(sys.argv[1])
media_type = MEDIA_TYPES[path.suffix.lower()]

try:
    invoice = extract_invoice(path.read_bytes(), media_type)
    print(invoice.model_dump_json(indent=2))
    print("✅ VALIDNO")
except ValidationError as e:
    print("❌ NIJE VALIDNO:")
    print(e)
except NotAnInvoiceError:
    print("⚠️ Dokument nije faktura")
