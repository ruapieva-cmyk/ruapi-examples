# OpenAI Codex CLI + RuAPI

`~/.codex/config.toml`:

```toml
model = "gpt-5.4-mini"          # название как на странице цен
model_provider = "ruapi"

[model_providers.ruapi]
name = "RuAPI"
base_url = "https://www.ruapi.ai/v1"
env_key = "RUAPI_API_KEY"
wire_api = "responses"
```

```bash
export RUAPI_API_KEY="sk-..."
codex
```

Примечание: `/v1/responses` в RuAPI не хранит историю и не поддерживает `previous_response_id`.
