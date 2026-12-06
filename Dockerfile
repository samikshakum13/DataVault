FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Dependencies first so this layer is cached when only code changes
COPY requirements.txt .
RUN pip install -r requirements.txt \
    && python -m spacy download en_core_web_sm

COPY src/ src/
COPY models/ models/
COPY app_flask.py frontend.html ./

RUN useradd --create-home appuser && chown -R appuser /app
USER appuser

# Cloud Run sets PORT; default to 8080 for local runs
ENV PORT=8080
EXPOSE 8080

CMD exec gunicorn app_flask:app --bind 0.0.0.0:${PORT} --workers 1 --threads 4 --timeout 120
