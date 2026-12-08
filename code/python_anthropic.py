# pip install anthropic
import os
import anthropic

client = anthropic.Anthropic(base_url="https://www.ruapi.ai", api_key=os.environ["RUAPI_API_KEY"])  # без /v1
msg = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=256,
    messages=[{"role": "user", "content": "Привет! Ответь одним предложением."}],
)
print(msg.content[0].text)
