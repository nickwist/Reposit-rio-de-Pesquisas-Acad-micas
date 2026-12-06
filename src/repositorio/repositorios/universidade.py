from pathlib import Path
from psycopg import Connection
from psycopg.rows import dict_row
from psycopg.errors import ForeignKeyViolation

PASTA_CONSULTAS = Path(__file__).resolve().parents[1] / "consultas"

def carregar_sql(nome : str) -> str:
    caminho = PASTA_CONSULTAS / nome
    return caminho.read_text(encoding="utf-8")

class UniversidadeRepositorio:
    def __init__(self, conn: Connection):
        self.conn = conn

    def listar(self):
        sql = carregar_sql("universidade_listar.sql")

        with self.conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute(sql)
            return cursor.fetchall()

    def buscar_por_id(self, id_universidade: int):
        sql = carregar_sql("universidade_por_id.sql")

        with self.conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute(sql, {"id_universidade": id_universidade})
            return cursor .fetchone()

    def inserir(self, nome: str, endereco: str | None):
        sql = carregar_sql("universidade_inserir.sql")

        with self.conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute(sql, {
                "nome": nome,
                "endereco": endereco
            })
            return cursor.fetchone()

    def atualizar(self, id_universidade: int, nome: str, endereco: str | None):
        sql = carregar_sql("universidade_atualizar.sql")

        with self.conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute(sql, {
                "id_universidade": id_universidade,
                "nome": nome,
                "endereco": endereco
            })
            return cursor.fetchone()

    def remover(self, id_universidade: int):
        sql = carregar_sql("universidade_remover.sql")

        with self.conn.cursor(row_factory=dict_row) as cursor:
            try:
                cursor.execute(sql, {"id_universidade": id_universidade})
            except ForeignKeyViolation:
                raise ValueError("Não é possível remover a universidade: existem pesquisas vinculadas.") from None

            return cursor.fetchone()

    