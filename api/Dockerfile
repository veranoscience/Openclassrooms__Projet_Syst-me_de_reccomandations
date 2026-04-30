FROM python:3.11-slim
WORKDIR /app

# Installer les dépendances
COPY api/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copier le code et les modèles
COPY api/main.py .
COPY models/ ./models/

# Exposer le port de l'API
EXPOSE 8000

# Lancer l'application FastAPI
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
