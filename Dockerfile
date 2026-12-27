FROM python:3.11-slim

WORKDIR /app

# Install system dependencies: compilers for multiple languages
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    gdb \
    make \
    openjdk-17-jdk-headless \
    nodejs \
    npm \
    git \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Expose port
EXPOSE 8000

# Start API server
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
