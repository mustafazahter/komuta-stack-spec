"""Örnek geliştirici aracı. Bu dosyayı kopyala, adını ve işini değiştir.

Kural: yan etkisi/para hareketi olan araç `confirm=True` olmalı (iki adımlı onay).
Ad `<stack>.<eylem>` (küçük harf, nokta); MCP'de nokta `_` olur (`ornek.selam` -> `ornek_selam`).
"""
from stack_kit import ToolError, emit, hook, tool


@tool("ornek.selam", "Selam verir / Says hello", scope="read")
def selam(isim: str = "dünya") -> dict:
    if len(isim) > 100:
        raise ToolError("isim çok uzun", code="invalid_args")
    emit("ornek.selamlandi", {"isim": isim})
    return {"mesaj": f"merhaba {isim}"}


@tool("ornek.gonder", "Örnek yan etkili araç: önce önizleme, sonra onay / Example side-effect tool",
      confirm=True, scope="admin")
def gonder(hedef: str, miktar: int = 1) -> dict:
    # Gerçek bir yan etki burada olur; confirm=True olduğu için onaysız çalışmaz.
    return {"hedef": hedef, "miktar": miktar, "durum": "tamam"}


@hook("ornek")
def gelen(req):
    """Gelen webhook: POST /hook/ornek (X-Signature ile HOOK_SECRET veya Bearer BRIDGE_TOKEN)."""
    return {"alindi": req.json()}
