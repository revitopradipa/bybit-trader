FROM python:3.13-slim

# Install uv.
COPY --from=ghcr.io/astral-sh/uv:0.5.20 /uv /uvx /bin/

# Copy the project into the image.
ADD . /app

# Sync the project into a new environment, using the frozen lockfile
WORKDIR /app
RUN uv sync --frozen

# entrypoint
CMD ["/app/.venv/bin/python", "-m", "app.main"]
