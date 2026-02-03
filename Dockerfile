# Use a slim Python image
FROM python:3.10-slim

# Set working directory
WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose Flask port (Render defaults to 10000 or 5000)
EXPOSE 5000

# Run the app (using run.py as your entry point)
CMD ["python", "run.py"]