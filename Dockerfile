# 1. Use the official Python 3.13 slim image (Requirement #1)
FROM python:3.13-slim

# 2. Install uv (the modern, fast Python package manager)
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# 3. Set environment variables for uv inside Docker
# We don't need a virtual environment inside a Docker container
ENV UV_LINK_MODE=copy
ENV UV_COMPILE_BYTECODE=1

# 4. Set the working directory
WORKDIR /app

# 5. Copy dependency files FIRST to leverage Docker's layer caching.
# If pyproject.toml doesn't change, Docker won't reinstall dependencies on rebuild.
COPY pyproject.toml uv.lock ./

# 6. Install dependencies
RUN uv sync --frozen --no-install-project

# 7. Copy the rest of the application code
COPY . .

# 8. Expose the port FastAPI runs on
EXPOSE 8000

# 9. Run the application
CMD ["uv", "run", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]