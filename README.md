# Repositório de Pesquisas Acadêmicas

Sistema de gerenciamento de pesquisas acadêmicas desenvolvido em Python, utilizando PostgreSQL como banco de dados.

O projeto disponibiliza operações de gerenciamento de dados, relatórios, interface de linha de comando (CLI) e API REST com FastAPI.

## Tecnologias utilizadas

- Python 3.14
- PostgreSQL 16
- Psycopg 3
- Pydantic
- FastAPI
- Uvicorn
- Pytest
- uv
- Docker e Docker Compose

## Requisitos

Para execução local:

- Python 3.14 ou superior
- PostgreSQL
- uv

Para execução com Docker:

- Docker Desktop
- Docker Compose

## Configuração

Clone o repositório:

```bash
git clone https://github.com/nickwist/Reposit-rio-de-Pesquisas-Acad-micas.git
cd Reposit-rio-de-Pesquisas-Acad-micas
```

Instale as dependências:

```bash
uv sync --locked
```

Crie um arquivo `.env` na raiz do projeto, utilizando `.env.example` como referência.

Configure as variáveis de conexão com o PostgreSQL:

```env
PGHOST=localhost
PGPORT=5432
PGDATABASE=repositorio_academico
PGUSER=postgres
PGPASSWORD=sua_senha
```

## Execução local

Crie o esquema do banco:

```bash
uv run repositorio banco criar-esquema
```

Insira os dados iniciais:

```bash
uv run repositorio banco povoar
```

Execute a aplicação:

```bash
uv run uvicorn repositorio.api:app --reload
```

A documentação interativa da API estará disponível em:

http://localhost:8000/docs

## Interface de linha de comando (CLI)

O sistema disponibiliza comandos para criação do esquema, povoamento e geração de relatórios.

Exemplos:

```bash
uv run repositorio banco criar-esquema
uv run repositorio banco povoar
uv run repositorio relatorio categorias
uv run repositorio relatorio universidades
```

## Docker Compose

Para construir as imagens e iniciar os serviços:

```bash
docker compose up --build -d
```

Verifique os containers:

```bash
docker compose ps
```

Crie o esquema do banco:

```bash
docker compose exec app repositorio banco criar-esquema
```

Insira os dados iniciais:

```bash
docker compose exec app repositorio banco povoar
```

Execute os relatórios:

```bash
docker