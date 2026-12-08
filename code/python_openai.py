# pip install openai
import os
from openai import OpenAI

client = OpenAI(base_url="https://www.ruapi.ai/v1", api_key=os.environ["RUAPI_API_KEY"])
resp = client.chat.completions.create(
    model="deepseek-flash",  # точное название со страницы цен
    messages=[{"role": "user", "content": "Привет! Ответь одним предложением."}],
)
print(resp.choices[0].message.content)
