FROM python:3.12.10-slim

WORKDIR /app

# Copiar requirements primero
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el resto del código
COPY . .

EXPOSE 8501

# Variables de entorno para mejor logging
ENV PYTHONUNBUFFERED=1

CMD ["streamlit", "run", "app/streamlit_app.py", "--server.address=0.0.0.0"]
