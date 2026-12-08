#!/usr/bin/env bash
# OpenAI-совместимый запрос
curl https://www.ruapi.ai/v1/chat/completions \
  -H "Authorization: Bearer $RUAPI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"deepseek-flash","messages":[{"role":"user","content":"Привет!"}]}'

# Anthropic-протокол (без /v1 в base URL; путь /v1/messages)
curl https://www.ruapi.ai/v1/messages \
  -H "x-api-key: $RUAPI_API_KEY" \
  -H "anthropic-version: 2023-06-01" \
  -H "Content-Type: application/json" \
  -d '{"model":"claude-haiku-5-5","max_tokens":256,"messages":[{"role":"user","content":"Привет!"}]}'
