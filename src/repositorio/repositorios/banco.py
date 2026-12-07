from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass

from psycopg import Connection
from psycopg_pool import ConnectionPool

from repositorio.db import criar_pool
from repositorio.servico.palavra_chave import PalavraChaveServico
from repositorio.servico.pesquisa import PesquisaServico
from repositorio.servico.relatorios import RelatoriosServico
from repositorio.servico.universidade import UniversidadeServico
from repositorio.servico.banco import BancoServico


@dataclass(frozen=True)
class SessaoBanco:
    conn: Connection
    banco: BancoServico
    universidades: UniversidadeServico
    palavras_chave: PalavraChaveServico
    relatorios: RelatoriosServico
    pesquisas: PesquisaServico


class BancoDados:
    """Fachada central de acesso ao PostgreSQL e aos serviços do repositório."""

    def __init__(
        self,
        pool: ConnectionPool | None = None,
        min_size: int = 2,
        espera: float = 10,
    ) -> None:
        self._pool_proprio = pool is None
        self.pool = (
            pool
            if pool is not None
            else criar_pool(min_size=min_size, espera=espera)
        )

    def _montar_sessao(self, conn: Connection) -> SessaoBanco:
        return SessaoBanco(
            conn=conn,
            banco=BancoServico(conn),
            universidades=UniversidadeServico(conn),
            palavras_chave=PalavraChaveServico(conn),
            relatorios=RelatoriosServico(conn),
            pesquisas=PesquisaServico(conn),
        )

    @contextmanager
    def conexao(self) -> Iterator[Connection]:
        with self.pool.connection() as conn:
            yield conn

    @contextmanager
    def sessao(self) -> Iterator[SessaoBanco]:
        with self.pool.connection() as conn:
            yield self._montar_sessao(conn)

    @contextmanager
    def transacao(self) -> Iterator[SessaoBanco]:
        with self.pool.connection() as conn:
            with conn.transaction():
                yield self._montar_sessao(conn)

    def fechar(self) -> None:
        if self._pool_proprio and not self.pool.closed:
            self.pool.close()

    def __enter__(self) -> "BancoDados":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.fechar()