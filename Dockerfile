FROM python:3.13-slim

WORKDIR /app

COPY pyproject.toml .
COPY src/ src/

RUN pip install --no-cache-dir .

ENV ANGELONE_MCP_TRANSPORT=streamable_http
ENV ANGELONE_MCP_PORT=8000

EXPOSE 8000

CMD ["angel-one-mcp"]
