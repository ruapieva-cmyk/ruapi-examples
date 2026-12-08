# Claude Code + RuAPI

Аккаунт Anthropic и подписка не нужны.

```bash
export ANTHROPIC_BASE_URL="https://www.ruapi.ai"   # без /v1
export ANTHROPIC_AUTH_TOKEN="sk-..."                # ваш ключ RuAPI
claude
```

Чтобы не вводить каждый раз, добавьте строки в `~/.zshrc` или `~/.bashrc`.

Если ошибка 404 — уберите `/v1` из адреса.
