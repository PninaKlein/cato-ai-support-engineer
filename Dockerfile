# Cato AI Support Engineer: the Streamlit app with the committed KB index and the retrieval models baked in.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 \
    MODELS_DIR=/opt/models PYTHONPATH=/app

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

# Retrieval models (dense, BM25, reranker), so a container answers without downloading anything.
COPY src/ src/
RUN python -c "from src import retrieval; [retrieval._model(k) for k in ('dense', 'sparse', 'rerank')]"

COPY . .
RUN useradd --create-home app && mkdir -p var && chown -R app:app /app var /opt/models
USER app

EXPOSE 8501
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8501/_stcore/health')"
CMD ["streamlit", "run", "src/app.py", "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true"]
