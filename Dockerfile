FROM python:3.12.5

# Install system dependencies for OpenCV and other libraries
RUN apt-get update && apt-get install -y \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    libglib2.0-0 \
    libgtk-3-0 \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy source code and configuration files
COPY /src /app
COPY main.py /app
COPY pyproject.toml /app
COPY uv.lock /app
COPY README.md /app

# Update pip and install UV
RUN pip install --no-cache-dir uv

# Create virtual environment
RUN uv venv --python 3.12.5

# Install dependencies using uv sync (which uses the lock file)
RUN uv sync --frozen

# Create directories for uploads and temp files
RUN mkdir -p uploads temp

# Expose port
EXPOSE 8001

# Run the application
CMD ["uv", "run", "main.py"]
