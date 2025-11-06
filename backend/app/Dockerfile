FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .

RUN python -m pip install --no-cahche-dir -r requirements.txt

COPY app/ ./app/

EXPOSE 5000

CMD ["python", "app/main.py"]