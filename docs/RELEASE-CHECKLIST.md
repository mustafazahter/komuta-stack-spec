English · [Türkçe](tr/RELEASE-CHECKLIST.md)

# Release checklist

Tick these in order before making the repo public. **Actually run** the command before ticking a box.

## Files
- [ ] `README.md` (English) and `README.tr.md` (Turkish) exist, with the same structure and the language-switch links at the top ([README-STANDARD.md](README-STANDARD.md))
- [ ] Docs are English in `docs/` with Turkish translations in `docs/tr/` (if the stack has docs); agent files (`CLAUDE.md`, `AGENTS.md`, skills) are English only
- [ ] `LICENSE` (MIT) with the right owner/year
- [ ] `komuta.yaml`, `Dockerfile`, `.env.example` (required); `docker-compose.yml`, `plugins/` (example + README, if you use the optional kit), `tests/`, `docs/` (recommended)
- [ ] `.gitignore` covers `.env`

## Validation
- [ ] `python tools/validate_stack.py .` → `GECTI`, 0 errors (a legacy `README.en.md` layout gives a warning with migration steps, not an error)
- [ ] `python tools/validate_stack.py . --strict` → no warnings either (or the reason for each warning is in the README)
- [ ] No unfilled placeholders (`<...>`) in the README and `.env.example`. In `komuta.yaml` a placeholder may stay only for what the reader supplies (target project, connections, repo, other fields the user fills in); the console asks for them when the plan is created
- [ ] Placeholders follow the console's rule ([KOMUTA-YAML.md](KOMUTA-YAML.md#21-placeholders-and-the-consoles-questions)): ASCII letters only, no Turkish letter, no `/`, no leading digit; no `<...>` in a comment at the end of a value line
- [ ] Tests are green (`python -m pytest -q`)
- [ ] `komuta.yaml` and `examples/*.yaml` passed Komuta MCP validation (with the placeholders replaced by real values)

## Security ([SECURITY.md](SECURITY.md))
- [ ] No secrets in the working tree; **none in git history either** (the `git log -p` output was scanned for token, secret, password)
- [ ] No personal values such as chat id, email, account number
- [ ] No inline value in sensitive-named env vars
- [ ] Money/side-effect tools use `confirm=True`; MODE/protection defaults are safe
- [ ] Addons are `private-only`; `network.public` only on services with a reason

## Honesty
- [ ] Every command in the README was run and verified
- [ ] Scope facts, and how to verify what was not tried, are written plainly under "Good to know" (e.g. Docker build, real apply, live integration)
- [ ] Prices are written as "approximate/monthly" and with the package name

## Trial release (private repo)
- [ ] While the repo was **private** it was published in your own account in Komuta (Review the plan → Publish)
- [ ] The service is healthy (probes pass), no errors in the log
- [ ] The steps for filling in `<...>` are clear in the README for someone who forks
- [ ] The trial service was **not deleted until you decide**; clean it up yourself when done (cost)

## Release
- [ ] The repo was made public
- [ ] Description + topics: `komuta`, `komuta-stack`
- [ ] If a video/walkthrough is ready, [COMMUNITY-VIDEO.md](COMMUNITY-VIDEO.md)
