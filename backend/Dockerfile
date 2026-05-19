# Use Python 3.12 slim
FROM python:3.12-slim

# Install uv for fast dependency management
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Set working directory
WORKDIR /app

# Enable bytecode compilation
ENV UV_COMPILE_BYTECODE=1

# Install dependencies first for caching
COPY pyproject.toml .
RUN uv pip install --system -r pyproject.toml

# Copy source code
COPY . .

# Create static cards directory
RUN mkdir -p static/cards

# Expose port 8080
EXPOSE 8080

# Run the FastAPI app
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
