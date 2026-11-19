# Geliştirici alanı

> EN: Developer guide for <STACK-NAME>. Add tools under plugins/, test them, redeploy.
> Rules: no secrets in git, keep confirm=True on side-effect tools.
> Fill the <...> markers before use.

## Araç ekleme

`plugins/ornek.py` dosyasını kopyala (ya da `python -m stack_kit new-plugin <ad>`). `from stack_kit import tool` ile
`@tool("<stack>.<eylem>", "açıklama", confirm=False, scope="read")` işaretle.
Yan etkisi olan araçlarda `confirm=True` bırak. Ardından `tests/` altına bir test ekle ve `python -m pytest -q tests` çalıştır.

## stack_kit güncelleme

`stack_kit/` vendor edilmiştir. Güncellemek için komuta-stack-kit reposunda:

```sh
scripts/sync-kit.sh <bu-repo> --skills
```

## Kurallar

- Sırrı koda, `komuta.yaml`'a veya `.env.example`'a yazma.
- `confirm=True` korumasını kaldırma.
