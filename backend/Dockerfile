FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY main.py .
COPY tests ./tests

RUN pip install --no-cache-dir pytest==8.3.5 httpx==0.28.1

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]