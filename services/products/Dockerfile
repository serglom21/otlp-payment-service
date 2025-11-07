# Products Service Dockerfile
# Uses Python 3.11 slim image

FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install dependencies first (for better Docker layer caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY telemetry.py .
COPY database.py .
COPY app.py .

# Environment variables
ENV PORT=5002
ENV PYTHONUNBUFFERED=1
ENV DB_PATH=/app/data/products.db

# Create directory for database
RUN mkdir -p /app/data

# Expose port
EXPOSE 5002

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
    CMD python -c "import httpx; httpx.get('http://localhost:5002/health')" || exit 1

# Run the application with uvicorn
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "5002", "--log-level", "info"]



