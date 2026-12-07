from collections.abc import Iterator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, Query, Request, Response, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from psycopg import errors
from pydantic import BaseModel, ConfigDict, Field

from repositorio.dto import AnaliseNova, PesquisaAlteracao, PesquisaNova
from repositorio.erros import (
    DadosInvalidos,
    Duplicidade,
    ErroDominio,
    NaoEncontrado,
    ReferenciaInvalida,
    RegraViolada,
    traduzir,
)
from repositorio.mensagens import mensagens
from repositorio.repositorios.banco import BancoDados, SessaoBanco


class UniversidadeEntrada(BaseModel):
    model_config = ConfigDict(frozen=True, str_strip_whitespace=True)

    nome: Annotated[str, Field(min_length=1, max_length=255)]
    endereco: Annotated[str | None, Field(max_length=255)] = None


class PalavraChaveEntrada(BaseModel):
    model_config = ConfigDict(frozen=True, str_strip_whitespace=True)

    palavra: Annotated[str, Field(min_length=1, max_length=100)]


@asynccontextmanager
async def lifespan(app: FastAPI):
    banco = BancoDados()
    app.state.banco = banco
    try:
        yield
    finally:
        banco.fechar()


app = FastAPI(
    title="Repositório de Pesquisas Acadêmicas",
    version="1.0.0",
    lifespan=lifespan,
)


def obter_sessao(request: Request) -> Iterator[SessaoBanco]:
    with request.app.state.banco.sessao() as sessao:
        yield sessao


SessaoDep = Annotated[SessaoBanco, Depends(obter_sessao)]


def _status_erro_dominio(exc: ErroDominio) -> int:
    if isinstance(exc, NaoEncontrado):
        return status.HTTP_404_NOT_FOUND
    if isinstance(exc, (Duplicidade, ReferenciaInvalida)):
        return status.HTTP_409_CONFLICT
    if isinstance(exc, (RegraViolada, DadosInvalidos)):
        return status.HTTP_422_UNPROCESSABLE_ENTITY
    return status.HTTP_400_BAD_REQUEST


@app.exception_handler(ErroDominio)
def tratar_erro_dominio(_request: Request, exc: ErroDominio) -> JSONResponse:
    return JSONResponse(
        status_code=_status_erro_dominio(exc),
        content={"erro": str(exc)},
    )


@app.exception_handler(errors.IntegrityError)
def tratar_integridade(_request: Request, exc: errors.IntegrityError) -> JSONResponse:
    traduzido = traduzir(exc)
    return JSONResponse(
        status_code=_status_erro_dominio(traduzido),
        content={"erro": str(traduzido)},
    )


@app.exception_handler(ValueError)
def tratar_valor_invalido(_request: Request, exc: ValueError) -> JSONResponse:
    mensagem = str(exc)
    codigo = (
        status.HTTP_404_NOT_FOUND
        if "não encontrada" in mensagem.lower()
        else status.HTTP_422_UNPROCESSABLE_ENTITY
    )
    return JSONResponse(status_code=codigo, content={"erro": mensagem})


@app.exception_handler(RequestValidationError)
def tratar_validacao(_request: Request, exc: RequestValidationError) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"erros": mensagens(exc.errors())},
    )


@app.get("/", tags=["Sistema"])
def raiz() -> dict[str, str]:
    return {"status": "online", "servico": "Repositório de Pesquisas Acadêmicas"}



# Pesquisas e Transações de Negócio



@app.post("/pesquisas", status_code=status.HTTP_201_CREATED, tags=["Pesquisas"])
def criar_pesquisa(nova: PesquisaNova, sessao: SessaoDep):
    return sessao.pesquisas.criar(nova)


@app.get("/pesquisas", tags=["Pesquisas"])
def listar_pesquisas(
    sessao: SessaoDep,
    titulo: str | None = None,
    categoria: str | None = None,
    status_submissao: str | None = None,
    universidade: str | None = None,
    limite: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    return sessao.pesquisas.listar(
        titulo=titulo,
        categoria=categoria,
        status_submissao=status_submissao,
        universidade=universidade,
        limite=limite,
        offset=offset,
    )


@app.get("/pesquisas/{id_pesquisa}", tags=["Pesquisas"])
def obter_pesquisa(id_pesquisa: int, sessao: SessaoDep):
    return sessao.pesquisas.obter(id_pesquisa)


@app.patch("/pesquisas/{id_pesquisa}", tags=["Pesquisas"])
def atualizar_pesquisa(
    id_pesquisa: int,
    alteracao: PesquisaAlteracao,
    sessao: SessaoDep,
):
    return sessao.pesquisas.atualizar(id_pesquisa, alteracao)


@app.delete(
    "/pesquisas/{id_pesquisa}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Pesquisas"],
)
def remover_pesquisa(id_pesquisa: int, sessao: SessaoDep) -> Response:
    sessao.pesquisas.remover(id_pesquisa)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.post(
    "/pesquisas/{id_pesquisa}/analise",
    status_code=status.HTTP_201_CREATED,
    tags=["Pesquisas"],
)
def analisar_pesquisa(
    id_pesquisa: int,
    analise: AnaliseNova,
    sessao: SessaoDep,
):
    return sessao.pesquisas.analisar(id_pesquisa, analise)



# Universidades



@app.get("/universidades", tags=["Universidades"])
def listar_universidades(sessao: SessaoDep):
    return sessao.universidades.listar()


@app.get("/universidades/{id_universidade}", tags=["Universidades"])
def obter_universidade(id_universidade: int, sessao: SessaoDep):
    return sessao.universidades.buscar_por_id(id_universidade)


@app.post("/universidades", status_code=status.HTTP_201_CREATED, tags=["Universidades"])
def criar_universidade(dados: UniversidadeEntrada, sessao: SessaoDep):
    return sessao.universidades.inserir(dados.nome, dados.endereco)


@app.put("/universidades/{id_universidade}", tags=["Universidades"])
def atualizar_universidade(
    id_universidade: int,
    dados: UniversidadeEntrada,
    sessao: SessaoDep,
):
    return sessao.universidades.atualizar(id_universidade, dados.nome, dados.endereco)


@app.delete(
    "/universidades/{id_universidade}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Universidades"],
)
def remover_universidade(id_universidade: int, sessao: SessaoDep) -> Response:
    sessao.universidades.remover(id_universidade)
    return Response(status_code=status.HTTP_204_NO_CONTENT)



# Palavras-Chave



@app.get("/palavras-chave", tags=["Palavras-Chave"])
def listar_palavras_chave(sessao: SessaoDep):
    return sessao.palavras_chave.listar()


@app.get("/palavras-chave/{id_chave}", tags=["Palavras-Chave"])
def obter_palavra_chave(id_chave: int, sessao: SessaoDep):
    return sessao.palavras_chave.buscar_por_id(id_chave)


@app.post("/palavras-chave", status_code=status.HTTP_201_CREATED, tags=["Palavras-Chave"])
def criar_palavra_chave(dados: PalavraChaveEntrada, sessao: SessaoDep):
    return sessao.palavras_chave.inserir(dados.palavra)


@app.put("/palavras-chave/{id_chave}", tags=["Palavras-Chave"])
def atualizar_palavra_chave(
    id_chave: int,
    dados: PalavraChaveEntrada,
    sessao: SessaoDep,
):
    return sessao.palavras_chave.atualizar(id_chave, dados.palavra)


@app.delete(
    "/palavras-chave/{id_chave}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Palavras-Chave"],
)
def remover_palavra_chave(id_chave: int, sessao: SessaoDep) -> Response:
    sessao.palavras_chave.remover(id_chave)
    return Response(status_code=status.HTTP_204_NO_CONTENT)



# Relatórios



@app.get("/relatorios/pesquisas-por-universidade", tags=["Relatórios"])
def relatorio_por_universidade(sessao: SessaoDep):
    return sessao.relatorios.pesquisas_por_universidade()


@app.get("/relatorios/pesquisas-por-categoria", tags=["Relatórios"])
def relatorio_por_categoria(sessao: SessaoDep):
    return sessao.relatorios.pesquisas_por_categoria()