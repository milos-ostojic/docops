import base64

from anthropic import Anthropic

from docops.config import settings
from docops.invoices import Invoice

MODEL = "claude-haiku-5-5"
SUPPORTED_MEDIA_TYPES = {"application/pdf", "image/png", "image/jpeg"}


def _file_block(data: bytes, media_type: str) -> dict:
    block_type = "document" if media_type == "application/pdf" else "image"
    return {
        "type": block_type,
        "source": {
            "type": "base64",
            "media_type": media_type,
            "data": base64.standard_b64encode(data).decode(),
        },
    }


def extract_invoice(data: bytes, media_type: str) -> Invoice:
    if media_type not in SUPPORTED_MEDIA_TYPES:
        raise ValueError(f"Nepodržan tip fajla: {media_type}")

    client = Anthropic(api_key=settings.anthropic_api_key)
    response = client.messages.create(
        model=MODEL,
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
                    _file_block(data, media_type),
                    {"type": "text", "text": "Izvuci podatke sa ove fakture."},
                ],
            }
        ],
    )

    tool_block = next(b for b in response.content if b.type == "tool_use")
    return Invoice.model_validate(tool_block.input)
