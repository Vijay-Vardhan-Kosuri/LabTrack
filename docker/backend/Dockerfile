FROM python:3.11-slim

WORKDIR /app

# System dependencies for mysqlclient and weasyprint
RUN apt-get update && apt-get install -y \
    gcc \
    pkg-config \
    default-libmysqlclient-dev \
    libpango-1.0-0 \
    libpangocairo-1.0-0 \
    libgdk-pixbuf2.0-0 \
    libffi-dev \
    libcairo2 \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements/ requirements/
RUN pip install --no-cache-dir -r requirements/production.txt

# Copy application
COPY . .

# Create non-root user
RUN addgroup --system labtrack && adduser --system --group labtrack
RUN chown -R labtrack:labtrack /app
USER labtrack

EXPOSE 8000
