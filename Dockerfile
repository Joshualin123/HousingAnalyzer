
# Start with a Python environment
FROM python:3.12-slim

# Set working directory inside container
WORKDIR /app

# Copy requirements first
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application filesy
COPY . .

# Run the pipeline
CMD ["python", "load.py"]
