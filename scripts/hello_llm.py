from anthropic import Anthropic

from docops.config import settings

client = Anthropic(api_key=settings.anthropic_api_key)

response = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=300,
    system="Ti si asistent za knjigovodstvo. Odgovaraj kratko, na srpskom.",
    messages=[
        {"role": "user", "content": "Šta je PDV i koliko je opšta stopa u Srbiji?"}
    ],
)


for block in response.content:
    print("Blok", block.type)
    if block.type == "text":
        print(block.text)

print(response.stop_reason)
print(response.usage)
