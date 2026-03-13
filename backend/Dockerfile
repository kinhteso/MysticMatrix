FROM python:3.12-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy app code
COPY . .

# Run database migrations and start server
CMD ["sh", "-c", "python -m alembic upgrade head && python seed_data.py && uvicorn main:app --host 0.0.0.0 --port 8000 --reload"]
