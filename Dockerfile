# Use official Python image
FROM python:3.10-slim

# Set work directory
WORKDIR /app

# Copy requirements (dependencies)
COPY requirements.txt ./

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app.py ./

# Copy .env file (for local dev; remove this line for production/public images)
COPY .env ./

# Set environment variables (optional, for python-dotenv to auto-load)
ENV PYTHONUNBUFFERED=1

# Run the application
CMD ["python", "app.py"]
