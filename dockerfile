FROM python:3.11-slim

# Instala o uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

# Copia os ficheiros de configuração, o README e a pasta src necessários para o build
COPY pyproject.toml uv.lock .python-version README.md ./
COPY src/ src/

# Sincroniza as dependências com o uv
RUN uv sync --frozen --no-dev

# Copia o restante conteúdo do projeto (testes, etc.)
COPY . .

EXPOSE 8000

CMD ["uv", "run", "uvicorn", "repositorio.api:app", "--host", "0.0.0.0", "--port", "8000"]