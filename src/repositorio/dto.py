from dataclasses import dataclass
from datetime import date
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

CategoriaPesquisa = Literal[
    "Artigo",
    "TCC",
    "Resumo Estendido",
    "Relatório",
    "Dissertação",
    "Tese",
]

StatusSubmissao = Literal[
    "Pendente",
    "Em Análise",
    "Aprovada",
    "Rejeitada",
]

IdPositivo = Annotated[int, Field(gt=0)]
TituloPesquisa = Annotated[str, Field(min_length=1, max_length=255)]
OrientadorPesquisa = Annotated[str, Field(min_length=1, max_length=255)]


def _validar_ano_limite(ano: int) -> int:
    limite_superior = date.today().year + 1
    if ano > limite_superior:
        raise ValueError(f"ano_publicacao não pode ser superior a {limite_superior}")
    return ano


#MODELOS DE ENTRADA


class PesquisaNova(BaseModel):
    model_config = ConfigDict(frozen=True, str_strip_whitespace=True)

    titulo: TituloPesquisa
    ano_publicacao: Annotated[int, Field(ge=1900)]
    categoria: CategoriaPesquisa
    id_universidade: IdPositivo
    orientador: OrientadorPesquisa | None = None
    resumo: str | None = None
    autores_ids: list[IdPositivo] = Field(default_factory=list)
    areas_ids: list[IdPositivo] = Field(default_factory=list)
    palavras_chave_ids: list[IdPositivo] = Field(default_factory=list)

    @field_validator("ano_publicacao")
    @classmethod
    def ano_valido(cls, v: int) -> int:
        return _validar_ano_limite(v)


class PesquisaAlteracao(BaseModel):
    model_config = ConfigDict(frozen=True, str_strip_whitespace=True)

    titulo: TituloPesquisa | None = None
    ano_publicacao: Annotated[int, Field(ge=1900)] | None = None
    orientador: OrientadorPesquisa | None = None
    resumo: str | None = None
    categoria: CategoriaPesquisa | None = None
    id_universidade: IdPositivo | None = None

    @field_validator("ano_publicacao")
    @classmethod
    def ano_valido(cls, v: int | None) -> int | None:
        return None if v is None else _validar_ano_limite(v)


class AnaliseNova(BaseModel):
    model_config = ConfigDict(frozen=True, str_strip_whitespace=True)

    id_usuario: IdPositivo
    status_submissao: Literal["Em Análise", "Aprovada", "Rejeitada"]
    justificativa: Annotated[str | None, Field(max_length=255)] = None
    data_analise: date = Field(default_factory=date.today)


#DTOs DE SAÍDA


@dataclass(frozen=True, slots=True)
class Pesquisa:
    id_pesquisa: int
    titulo: str
    ano_publicacao: int
    orientador: str | None
    resumo: str | None
    categoria: str
    status_submissao: str
    id_universidade: int


@dataclass(frozen=True, slots=True)
class CatalogoPesquisa:
    id_pesquisa: int
    titulo: str
    categoria: str
    ano_publicacao: int
    orientador: str | None
    resumo: str | None
    status_submissao: str
    universidade: str
    autores: str | None
    areas: str | None
    palavras_chave: str | None


@dataclass(frozen=True, slots=True)
class Analise:
    id_pesquisa: int
    id_usuario: int
    data_analise: date
    justificativa: str | None