from pathlib import Path

from psycopg import Connection
from psycopg.rows import dict_row

PASTA_CONSULTAS = Path(__file__).resolve().parents[1] / "consultas"

def carregar_sql(nome: str) -> str:
    caminho = PASTA_CONSULTAS / nome
    return caminho.read_text(encoding="utf-8")


class RelatoriosRepositorio:
    def __init__(self, conn: Connection):
        self.conn = conn

    def pesquisas_por_universidade(self):
        sql = carregar_sql("relatorio_pesquisas_por_universidade.sql")

        with self.conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute(sql)
            return cursor.fetchall()

    def pesquisas_por_categoria(self):
        sql = carregar_sql("relatorio_pesquisas_por_categoria.sql")

        with self.conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute(sql)
            return cursor.fetchall()
