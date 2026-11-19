#!/bin/sh
# Etkileşimli kurulum sihirbazı (şablon): .env oluşturur ve doğrulayıcıyı çalıştırır.
set -eu
cd "$(dirname "$0")/.."

if [ -f .env ]; then
  printf '.env zaten var, dokunmuyorum.\n'
else
  cp .env.example .env
  token=$(python3 -c "import secrets; print(secrets.token_urlsafe(36))")
  hook=$(python3 -c "import secrets; print(secrets.token_urlsafe(36))")
  sed -i.bak "s|^BRIDGE_TOKEN=.*|BRIDGE_TOKEN=${token}|; s|^HOOK_SECRET=.*|HOOK_SECRET=${hook}|" .env
  rm -f .env.bak
  printf '.env oluşturuldu (BRIDGE_TOKEN ve HOOK_SECRET yerelde üretildi). .env git dışındadır.\n'
fi

printf 'Sonraki adım: komuta.yaml içindeki <...> değerlerini doldur ve doğrula:\n'
printf '  python tools/validate_stack.py .   (stack-spec reposundan)\n'
