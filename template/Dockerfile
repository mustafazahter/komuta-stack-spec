# <STACK-ADI> imajı. Komuta kaynaktan build eder; imaj yalnız linux/amd64.
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# stack_kit/ vendor edilmiştir (komuta-stack-kit reposunda: scripts/sync-kit.sh <bu-repo>)
COPY stack_kit ./stack_kit
COPY src ./src
COPY plugins ./plugins
# Komuta diski için uygulama uid/gid 1000 ile çalışmalı ve /data imajda 1000'e ait olmalı.
# Root olarak başlayıp diski başka uid'e chown etme: sonraki yayında platformun disk hazırlığı bozulur.
RUN useradd --create-home --uid 1000 --user-group app && mkdir -p /data && chown -R app:app /data /app
USER app

ENV PYTHONPATH=/app:/app/src
EXPOSE 8080
CMD ["python", "-m", "app.main"]
