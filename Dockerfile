# Minimal stdlib-only image for running the AllWays Reconcile Board MCP server (stdio).
# Build: docker build -t allways-reconcile-mcp .
# Run:   docker run -i --rm allways-reconcile-mcp
FROM python:3.12-slim

WORKDIR /app

COPY . /app

ENV PYTHONDONTWRITEBYTECODE=1

ENTRYPOINT ["python3", "mcp/server.py"]
