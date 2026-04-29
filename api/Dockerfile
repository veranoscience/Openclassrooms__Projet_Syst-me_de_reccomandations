FROM python:3.11-slim
WORKDIR /app

# Installer les dépendances
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copier les notebooks et les données
COPY main.py .
COPY ../models/ ./models/

# Exposer le port de l'API
EXPOSE 8000

# Lancer l'application FastAPI
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
