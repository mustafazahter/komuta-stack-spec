# plugins/

Drop `*.py` files here; stack_kit loads each at startup (those starting with `_` are skipped). Copy `ornek.py` and
write your own tool with `from stack_kit import tool`. Anything with side effects must use `confirm=True`.
New plugin template: `python -m stack_kit new-plugin <name>`. If one plugin fails the others keep loading;
the error shows up as `plugin_errors` in `GET /bridge/manifest`.

This folder belongs to the optional komuta-stack-kit; a stack without the kit does not need it.
