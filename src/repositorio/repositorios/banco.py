from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass

from psycopg import Connection
from psycopg_pool import ConnectionPool

from repositorio.db import criar_pool
from repositorio.servico.palavra_chave import PalavraChaveServico
from repositorio.servico.relatorios import RelatoriosServico
from repositorio.servico.universidade import UniversidadeServico


@dataclass(frozen=True)
class SessaoBanco:
    conn: Connection
    universidades: UniversidadeServico
    palavras_chave: PalavraChaveServico
    relatorios: RelatoriosServico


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

    @contextmanager
    def conexao(self) -> Iterator[Connection]:
        """Entrega uma conexão ativa do pool."""
        with self.pool.connection() as conn:
            yield conn

    @contextmanager
    def sessao(self) -> Iterator[SessaoBanco]:
        """Entrega uma sessão com a conexão e os serviços já instanciados."""
        with self.pool.connection() as conn:
            yield SessaoBanco(
                conn=conn,
                universidades=UniversidadeServico(conn),
                palavras_chave=PalavraChaveServico(conn),
                relatorios=RelatoriosServico(conn),
            )

    @contextmanager
    def transacao(self) -> Iterator[SessaoBanco]:
        """Executa múltiplas operações de serviço em uma única transação atômica."""
        with self.pool.connection() as conn:
            with conn.transaction():
                yield SessaoBanco(
                    conn=conn,
                    universidades=UniversidadeServico(conn),
                    palavras_chave=PalavraChaveServico(conn),
                    relatorios=RelatoriosServico(conn),
                )

    def fechar(self) -> None:
        """Encerra o pool de conexões se ele foi criado por esta instância."""
        if self._pool_proprio and not self.pool.closed:
            self.pool.close()

    def __enter__(self) -> "BancoDados":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.fechar()