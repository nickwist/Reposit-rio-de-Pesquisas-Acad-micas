from pathlib import Path
from psycopg import Connection
from psycopg.rows import dict_row

PASTA_CONSULTAS = Path(__file__).resolve().parents[1] / "consultas"

def carregar_sql(nome: str) -> str:
    caminho = PASTA_CONSULTAS / nome
    return caminho.read_text(encoding="utf-8")

class PalavraChaveRepositorio:
    def __init__(self, conn: Connection):
        self.conn = conn

    def listar(self):
        sql = carregar_sql("palavra_chave_listar.sql")
        with self.conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute(sql)
            return cursor.fetchall()

    def buscar_por_id(self, id_chave: int):
        sql = carregar_sql("palavra_chave_por_id.sql")
        with self.conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute(sql, {"id_chave": id_chave})
            return cursor.fetchone()

    def inserir(self, palavra: str):
        sql = carregar_sql("palavra_chave_inserir.sql")
        with self.conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute(sql, {"palavra": palavra})
            return cursor.fetchone()

    def atualizar(self, id_chave: int, palavra: str):
        sql = carregar_sql("palavra_chave_atualizar.sql")
        with self.conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute(
                sql,
                {"id_chave": id_chave, "palavra": palavra}
            )
            return cursor.fetchone()

    def remover(self, id_chave: int):
        sql = carregar_sql("palavra_chave_remover.sql")
        with self.conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute(sql, {"id_chave": id_chave})
            return cursor.fetchone()
