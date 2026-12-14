# ruapi-examples

Примеры подключения популярных AI-инструментов и SDK к [RuAPI](https://ruapi.ai) — API-шлюзу с OpenAI- и Anthropic-совместимыми эндпоинтами (Claude, GPT, Gemini, DeepSeek, Qwen, Grok, GLM, Kimi и др.).

[English version below](#english)

## Адреса

| Протокол | Base URL | Когда использовать |
|---|---|---|
| OpenAI-совместимый | `https://www.ruapi.ai/v1` | большинство инструментов и SDK |
| Anthropic (нативный) | `https://www.ruapi.ai` — **без `/v1`** | Claude Code, Anthropic SDK, Cline с провайдером Anthropic |

Ключ: `Authorization: Bearer sk-...` (для `/v1/messages` также подходит `x-api-key`).
Название модели должно **в точности** совпадать со страницей [цен](https://ruapi.ai/pricing), включая регистр и префикс.

## Инструменты

| Инструмент | Инструкция |
|---|---|
| Claude Code | [tools/claude-code.md](tools/claude-code.md) |
| OpenAI Codex CLI | [tools/codex.md](tools/codex.md) |
| Cline (VS Code) | [tools/cline.md](tools/cline.md) |
| Cherry Studio | [tools/cherry-studio.md](tools/cherry-studio.md) |

## Разборы

| Тема | Статья |
|---|---|
| Claude заблокировали: как продолжить работу в Claude Code | [tools/claude-zablokirovali.md](tools/claude-zablokirovali.md) |
| Аналог OpenRouter из России: перенос проекта за 5 минут | [tools/analog-openrouter.md](tools/analog-openrouter.md) |
| Ошибки API 401, 403, 404, 429, 5xx | [tools/oshibki-api.md](tools/oshibki-api.md) |

## Код

| Язык | Пример |
|---|---|
| curl | [code/curl.sh](code/curl.sh) |
| Python (OpenAI SDK) | [code/python_openai.py](code/python_openai.py) |
| Python (Anthropic SDK) | [code/python_anthropic.py](code/python_anthropic.py) |
| Node.js (OpenAI SDK) | [code/node_openai.mjs](code/node_openai.mjs) |

## Частые ошибки

| Код | Что значит | Что делать |
|---|---|---|
| 401 | ключ неверный, истёк, отключён или исчерпан бюджет ключа | проверьте ключ в консоли |
| 403 | недостаточно средств или ключу запрещена эта модель | пополните баланс / проверьте белый список моделей ключа |
| 404 | неверный адрес | OpenAI-протокол — с `/v1`, Anthropic — без `/v1` |
| 404 `model_not_found` | опечатка в названии модели | скопируйте название со страницы цен |
| 429 | слишком много запросов | повторите позже |

Подробнее: [docs.ruapi.ai](https://docs.ruapi.ai).

## Важно

- Не публикуйте свой ключ в коде и скриншотах. Используйте переменные окружения.
- Цены и список моделей меняются — актуальные данные только на [ruapi.ai/pricing](https://ruapi.ai/pricing).
- Репозиторий ведёт команда RuAPI; новости и разборы — в Telegram-канале [«Нейросети без границ»](https://t.me/neuroseti_bez_granic). Официальная документация — [docs.ruapi.ai](https://docs.ruapi.ai).

---

## English

Configuration examples for connecting AI tools and SDKs to [RuAPI](https://ruapi.ai), an API gateway with OpenAI- and Anthropic-compatible endpoints.

- OpenAI-compatible base URL: `https://www.ruapi.ai/v1`
- Anthropic-native base URL: `https://www.ruapi.ai` (**no `/v1`**)
- Auth: `Authorization: Bearer sk-...`
- Model names must exactly match the [pricing page](https://ruapi.ai/pricing).

See the `tools/` and `code/` folders. Maintained by the RuAPI team (Telegram channel «Нейросети без границ»). Official docs: [docs.ruapi.ai](https://docs.ruapi.ai).

License: MIT
