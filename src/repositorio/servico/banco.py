from pathlib import Path

from repositorio.consultas import sql_de
from psycopg import Connection


class BancoServico:
    def __init__(self, conn: Connection) -> None:
        self.conn = conn

    def criar_esquema(self) -> None:
        caminho = (
            Path(__file__).resolve().parent.parent
            / "sql"
            / "esquema.sql"
        )
        esquema = caminho.read_text(encoding="utf-8")
        self.conn.execute(esquema)

    def povoar(self) -> None:
        caminho = (
            Path(__file__).resolve().parent.parent
            / "sql"
            / "dados.sql"
        )
        dados = caminho.read_text(encoding="utf-8")

        self.conn.execute(sql_de("controle_povoamento_criar"))

        executado = self.conn.execute(
            sql_de("controle_povoamento_verificar")
        ).fetchone()

        if executado:
            print("O povoamento já foi realizado.")
            return

        possui_dados = self.conn.execute(
            sql_de("controle_povoamento_verificar_dados")
        ).fetchone()[0]

        if possui_dados:
            raise ValueError(
                "O banco já possui dados. O povoamento foi cancelado."
            )

        self.conn.execute(dados)

        self.conn.execute(sql_de("controle_povoamento_registrar"))