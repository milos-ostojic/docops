import base64
import json
import sys
from pathlib import Path

from anthropic import Anthropic
from pydantic import ValidationError

from docops.config import settings
from docops.invoices import Invoice


MEDIA_TYPES = {
    ".pdf": "application/pdf",
    ".jpg": "image/pdf",
    ".jpeg": "image/pdf",
    ".png": "image/pdf",
}

path = Path(sys.argv[1])
media_type = MEDIA_TYPES[path.suffix.lower()]
data = base64.standard_b64encode(path.read_bytes()).decode()


block_type = "document" if media_type == "application/pdf" else "image"
file_block = {
    "type": block_type,
    "source": {"type": "base64", "media_type": media_type, "data": data},
}


client = Anthropic(api_key=settings.anthropic_api_key)


response = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=4000,
    system="Izvuci podatke sa fakture pomoću alata save_invoice.",
    tools=[
        {
            "name": "save_invoice",
            "description": "Sačuvaj podatke izvučene sa fakture.",
            "input_schema": Invoice.model_json_schema(),
        }
    ],
    tool_choice={"type": "tool", "name": "save_invoice"},
    messages=[
        {
            "role": "user",
            "content": [
                file_block,
                {"type": "text", "text": "Izvuci podatke sa ove fakture."},
            ],
        }
    ],
)


print("STOP REASON:", response.stop_reason)
print(
    "TOKENI:",
    response.usage.input_tokens,
    "ulaz /",
    response.usage.output_tokens,
    "izlaz",
)

tool_block = next(b for b in response.content if b.type == "tool_use")

print(json.dumps(tool_block.input, indent=2, ensure_ascii=False))
try:
    Invoice.model_validate(tool_block.input)
    print("✅ VALIDNO")
except ValidationError as e:
    print("❌ NIJE VALIDNO:")
    print(e)
