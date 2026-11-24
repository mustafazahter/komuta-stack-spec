English · [Türkçe](tr/DEVELOPER.md)

# Developer area

Developer guide for <STACK-NAME>. This applies to the layout with the optional komuta-stack-kit (`stack_kit/`, `plugins/`); a stack without the kit has no `plugins/` folder.

## Adding a tool

Copy `plugins/ornek.py` (or run `python -m stack_kit new-plugin <name>`). Mark it with `from stack_kit import tool` and
`@tool("<stack>.<action>", "description", confirm=False, scope="read")`.
Keep `confirm=True` on tools with side effects. Then add a test under `tests/` and run `python -m pytest -q tests`.

## Updating stack_kit

`stack_kit/` is vendored. To update it, in the komuta-stack-kit repo:

```sh
scripts/sync-kit.sh <this-repo> --skills
```

## Rules

- Do not write a secret into code, `komuta.yaml` or `.env.example`.
- Do not remove the `confirm=True` protection.
