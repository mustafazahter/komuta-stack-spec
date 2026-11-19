"""Şablon uygulaması: stack_kit köprüsünü açar (/health, /bridge/*, /hook/*, /mcp).

Araçlar `plugins/` klasörüne yazılır; stack_kit açılışta yükler.
"""
from __future__ import annotations

import os

from stack_kit import configure, run

configure(name=os.environ.get("STACK_NAME", "stack"), version=os.environ.get("STACK_VERSION", "0.1.0"))

if __name__ == "__main__":
    run()
