FROM python:3.11-slim
WORKDIR /app

COPY backend/requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt

COPY backend/app/ ./app/
COPY frontend/build ./app/static

# Debug: List static files
RUN ls -la ./app/static/ || echo "Static folder not found"

EXPOSE 5000

CMD ["python", "app/main.py"]