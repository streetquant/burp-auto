# Dockerfile for Burp Auto Framework Enhanced Edition
# Provides a containerized environment for running the framework

# Use Ubuntu as the base image for better browser support
FROM ubuntu:22.04

# Set environment variables
ENV DEBIAN_FRONTEND=noninteractive \
    PYTHON_VERSION=3.11 \
    NODE_VERSION=18 \
    PLAYWRIGHT_VERSION=1.40.0

# Install system dependencies
RUN apt-get update && apt-get install -y \
    # Python dependencies
    python3.11 \
    python3.11-dev \
    python3.11-venv \
    python3-pip \
    # Build tools
    build-essential \
    curl \
    wget \
    git \
    # Browser dependencies
    ca-certificates \
    fonts-liberation \
    libappindicator3-1 \
    libasound2 \
    libatk-bridge2.0-0 \
    libatk1.0-0 \
    libcups2 \
    libdbus-1-3 \
    libgdk-pixbuf2.0-0 \
    libnspr4 \
    libnss3 \
    libx11-xcb1 \
    libxcomposite1 \
    libxdamage1 \
    libxrandr2 \
    xvfb \
    # Additional dependencies
    libcairo2 \
    libgbm1 \
    libglib2.0-0 \
    libgtk-3-0 \
    libpango-1.0-0 \
    libstdc++6 \
    libx11-6 \
    libxcb1 \
    libxext6 \
    libxfixes3 \
    libxi6 \
    libxrender1 \
    libxtst6 \
    xdg-utils \
    # Clean up
    && rm -rf /var/lib/apt/lists/*

# Create symbolic links for python and pip
RUN ln -sf /usr/bin/python3.11 /usr/bin/python && \
    ln -sf /usr/bin/python3.11 /usr/bin/python3

# Upgrade pip
RUN pip3 install --upgrade pip setuptools wheel

# Set working directory
WORKDIR /app

# Copy requirements files
COPY requirements-enhanced.txt .

# Install Python dependencies
RUN pip3 install --no-cache-dir -r requirements-enhanced.txt

# Install Playwright browsers
RUN playwright install-deps
RUN playwright install chromium firefox webkit

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p output logs data models templates config

# Set proper permissions
RUN chmod +x main.py
RUN chmod +x scripts/*.py

# Expose ports
EXPOSE 8000 8080

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python3 -c "import sys; sys.exit(0)"

# Default command
CMD ["python3", "main.py", "--help"]