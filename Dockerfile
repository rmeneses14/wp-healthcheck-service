# Imagen base liviana de Python. Pin a versión concreta (no :latest)
# para builds reproducibles.
FROM python:3.13-slim

# No generar .pyc y no bufferear stdout (mejores logs en contenedor).
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Instalar dependencias primero (aprovecha la cache de capas de Docker:
# si requirements.txt no cambia, no reinstala en cada build).
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el código de la app.
COPY app/ ./app/

# Puerto interno del servicio.
EXPOSE 8000

# Arranque. El host 0.0.0.0 es necesario para que el contenedor acepte
# conexiones desde fuera de sí mismo (Nginx).
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
