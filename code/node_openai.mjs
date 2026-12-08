// npm install openai
import OpenAI from "openai";

const client = new OpenAI({ baseURL: "https://www.ruapi.ai/v1", apiKey: process.env.RUAPI_API_KEY });
const resp = await client.chat.completions.create({
  model: "deepseek-flash", // точное название со страницы цен
  messages: [{ role: "user", content: "Привет! Ответь одним предложением." }],
});
console.log(resp.choices[0].message.content);
