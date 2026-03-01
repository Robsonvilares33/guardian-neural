FROM python:3.12-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy all source files
COPY . .

# Create runtime directories
RUN mkdir -p logs data .sandbox

# Expose WebSocket port
EXPOSE 8765

CMD ["python", "main.py"]
