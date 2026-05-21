# --- Stage 1: Build the Frontend ---
FROM node:20-slim AS frontend-build
WORKDIR /app/frontend

# Copy package files and install dependencies
COPY frontend/package.json ./
RUN npm install

# Copy source code and build
COPY frontend/ ./
RUN npm run build

# --- Stage 2: Build the Backend & Final Container ---
FROM python:3.11-slim
WORKDIR /app

# Install system dependencies if needed (e.g., for some python libs)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy backend requirements and install
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy the Flask app
COPY app.py ./

# Copy the built frontend from Stage 1 into the location Flask expects
COPY --from=frontend-build /app/frontend/dist ./frontend/dist

# Expose the port (using 5001 to match your current setup)
EXPOSE 5001

# Run the app with gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:5001", "app:app"]
