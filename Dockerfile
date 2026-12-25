FROM python:3.12-slim

LABEL io.modelcontextprotocol.server.name="io.github.Mattooo-9/gpu-price-radar-mcp"

WORKDIR /app

# Create non-root user for safe MCP execution checks
RUN useradd -m -u 1000 mcpuser

COPY gpu_radar.py mcp_server.py alert_bot.py ./
RUN chown -R mcpuser:mcpuser /app

USER mcpuser

ENTRYPOINT ["python", "mcp_server.py"]
