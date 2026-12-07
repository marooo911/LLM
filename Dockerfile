# Image unique utilisée par les services backend et frontend (voir docker-compose.yml).
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 \
    PIP_DEFAULT_TIMEOUT=300 PIP_RETRIES=10 PIP_ROOT_USER_ACTION=ignore
WORKDIR /app

# PyTorch version CPU (beaucoup plus légère que la version CUDA).
RUN pip install torch --index-url https://download.pytorch.org/whl/cpu
COPY backend/requirements.txt backend/requirements.txt
COPY frontend/requirements.txt frontend/requirements.txt
RUN pip install -r backend/requirements.txt -r frontend/requirements.txt

COPY backend backend
COPY frontend frontend
COPY scripts scripts
COPY data/evaluation data/evaluation
COPY data/samples data/samples

EXPOSE 8000 8501
