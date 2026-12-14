# Аналог OpenRouter из России: как перенести проект за 5 минут

С 11 мая 2026 года OpenRouter перестал принимать оплату от аккаунтов, связанных с Россией (об этом писали Skillbox и другие издания), а для «неподходящего» адреса оплаты в интерфейсе появилась плашка: модели OpenAI, Anthropic и Google недоступны. Хорошая новость: OpenRouter работает по стандарту OpenAI API, поэтому переезд на другой OpenAI-совместимый сервис — это замена трёх параметров. Ниже — пошагово для кода и популярных инструментов.

## Что меняется при переезде

- base_url — адрес сервиса (у OpenRouter это https://openrouter.ai/api/v1).
- API-ключ.
- Названия моделей. У OpenRouter они с префиксом провайдера (например, anthropic/…, openai/…), у других сервисов формат может отличаться — берите точные названия со страницы цен.

Примеры ниже — с адресом RuAPI (это наш сервис, материал подготовила команда RuAPI). Для любого другого OpenAI-совместимого сервиса меняются только адрес и ключ.

## Python (библиотека openai)

```
from openai import OpenAI
client = OpenAI(
    base_url="https://www.ruapi.ai/v1",
    api_key="sk-...",
)
r = client.chat.completions.create(
    model="claude-sonnet-5-5",
    messages=[{"role": "user", "content": "Привет!"}],
)
print(r.choices[0].message.content)
```

## Node.js

```
import OpenAI from "openai";
const client = new OpenAI({
  baseURL: "https://www.ruapi.ai/v1",
  apiKey: process.env.API_KEY,
});
```

## Инструменты

- Cline: провайдер OpenAI Compatible, Base URL https://www.ruapi.ai/v1. Для моделей Claude лучше провайдер Anthropic с адресом без /v1 — так работает кэширование.
- Cursor: в настройках моделей — свой OpenAI API Key и Override OpenAI Base URL.
- Codex CLI: свой провайдер в ~/.codex/config.toml (base_url, env_key, wire_api).
- n8n: в учётных данных OpenAI поменяйте Base URL.

Готовые конфиги для всех четырёх: [github.com/ruapieva-cmyk/ruapi-examples](https://github.com/ruapieva-cmyk/ruapi-examples)

## Что не переедет само

- Параметры, которые есть только у OpenRouter: список запасных моделей (models), настройки маршрутизации по провайдерам (provider), transforms. Другой сервис их проигнорирует или вернёт ошибку — уберите их, а запасную модель переключайте в своём коде по коду ошибки.
- Служебные заголовки HTTP-Referer и X-Title нужны только OpenRouter, их можно удалить.
- Если вы считали расходы по отчётам OpenRouter — проверьте, что новый сервис показывает стоимость каждого запроса и разбивку на кэш.

## Чек-лист перед переездом

- Нужные модели есть в списке и обновляются.
- Есть юрлицо, оферта и возврат неиспользованного остатка.
- Стоимость каждого запроса видна в логах.
- Ключу можно задать бюджет и список моделей.
- Начните с небольшой суммы и прогоните свои реальные запросы.

Канал команды RuAPI — разборы настроек и реальные замеры расходов: [t.me/neuroseti_bez_granic](https://t.me/neuroseti_bez_granic)
