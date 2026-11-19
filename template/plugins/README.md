# plugins/

> EN: Drop `*.py` files here; stack_kit loads each at startup. Use `@tool` from `stack_kit`.
> Anything with side effects must use `confirm=True`.

Bu klasördeki her `*.py` dosyası açılışta yüklenir (`_` ile başlayanlar hariç). `ornek.py` kopyala,
`from stack_kit import tool` ile kendi aracını yaz. Yan etkisi olan araçlar `confirm=True` olmalı.
Yeni plugin şablonu: `python -m stack_kit new-plugin <ad>`. Bir plugin hata verirse diğerleri yüklenmeye devam eder;
hata `GET /bridge/manifest` içinde `plugin_errors` olarak görünür.
