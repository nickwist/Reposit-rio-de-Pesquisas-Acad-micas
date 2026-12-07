from typing import Any

from psycopg import Connection, sql
from psycopg.rows import class_row

from repositorio.consultas import sql_de
from repositorio.dto import Analise, AnaliseNova, CatalogoPesquisa, Pesquisa, PesquisaNova
from repositorio.erros import DadosInvalidos

EDITAVEIS = {
    "titulo",
    "ano_publicacao",
    "orientador",
    "resumo",
    "categoria",
    "id_universidade",
}


def _escapar_like(texto: str) -> str:
    return texto.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


class PesquisaRepositorio:
    def __init__(self, conn: Connection) -> None:
        self.conn = conn
        self._rf_pesquisa = class_row(Pesquisa)
        self._rf_catalogo = class_row(CatalogoPesquisa)
        self._rf_analise = class_row(Analise)

    def inserir(self, nova: PesquisaNova) -> Pesquisa:
        params = {
            "titulo": nova.titulo,
            "ano_publicacao": nova.ano_publicacao,
            "orientador": nova.orientador,
            "resumo": nova.resumo,
            "categoria": nova.categoria,
            "id_universidade": nova.id_universidade,
        }
        with self.conn.cursor(row_factory=self._rf_pesquisa) as cur:
            cur.execute(sql_de("pesquisa_inserir"), params)
            criada = cur.fetchone()
            assert criada is not None
            return criada

    def vincular_autores(self, id_pesquisa: int, autores_ids: list[int]) -> None:
        if not autores_ids:
            return
        lote = [{"id_usuario": uid, "id_pesquisa": id_pesquisa} for uid in autores_ids]
        with self.conn.cursor() as cur:
            cur.executemany(sql_de("pesquisa_vincular_autor"), lote)

    def vincular_areas(self, id_pesquisa: int, areas_ids: list[int]) -> None:
        if not areas_ids:
            return
        lote = [{"id_pesquisa": id_pesquisa, "id_area": aid} for aid in areas_ids]
        with self.conn.cursor() as cur:
            cur.executemany(sql_de("pesquisa_vincular_area"), lote)

    def vincular_palavras_chave(self, id_pesquisa: int, chaves_ids: list[int]) -> None:
        if not chaves_ids:
            return
        lote = [{"id_chave": cid, "id_pesquisa": id_pesquisa} for cid in chaves_ids]
        with self.conn.cursor() as cur:
            cur.executemany(sql_de("pesquisa_vincular_palavra_chave"), lote)

    def obter_por_id(self, id_pesquisa: int) -> Pesquisa | None:
        with self.conn.cursor(row_factory=self._rf_pesquisa) as cur:
            cur.execute(sql_de("pesquisa_por_id"), {"id_pesquisa": id_pesquisa})
            return cur.fetchone()

    def obter_catalogo_por_id(self, id_pesquisa: int) -> CatalogoPesquisa | None:
        with self.conn.cursor(row_factory=self._rf_catalogo) as cur:
            cur.execute(sql_de("pesquisa_catalogo_por_id"), {"id_pesquisa": id_pesquisa})
            return cur.fetchone()

    def listar_catalogo(
        self,
        *,
        titulo: str | None = None,
        categoria: str | None = None,
        status_submissao: str | None = None,
        universidade: str | None = None,
        limite: int = 20,
        offset: int = 0,
    ) -> list[CatalogoPesquisa]:
        condicoes: list[sql.SQL] = []
        params: dict[str, Any] = {
            "lim": max(1, min(limite, 100)),
            "off": max(0, offset),
        }

        if titulo:
            condicoes.append(sql.SQL("titulo ILIKE %(titulo)s ESCAPE '\\'"))
            params["titulo"] = f"%{_escapar_like(titulo)}%"
        if categoria:
            condicoes.append(sql.SQL("categoria = %(categoria)s"))
            params["categoria"] = categoria
        if status_submissao:
            condicoes.append(sql.SQL("status_submissao = %(status)s"))
            params["status"] = status_submissao
        if universidade:
            condicoes.append(sql.SQL("universidade ILIKE %(univ)s ESCAPE '\\'"))
            params["univ"] = f"%{_escapar_like(universidade)}%"

        where = sql.SQL(" AND ").join(condicoes) if condicoes else sql.SQL("TRUE")
        query = sql.SQL(
            """
            SELECT
                id_pesquisa,
                titulo,
                categoria::TEXT AS categoria,
                ano_publicacao,
                orientador,
                resumo,
                status_submissao::TEXT AS status_submissao,
                universidade,
                autores,
                areas,
                palavras_chave
            FROM vw_catalogo_pesquisas
            WHERE {}
            ORDER BY ano_publicacao DESC, id_pesquisa ASC
            LIMIT %(lim)s OFFSET %(off)s
            """
        ).format(where)

        with self.conn.cursor(row_factory=self._rf_catalogo) as cur:
            cur.execute(query, params)
            return cur.fetchall()

    def atualizar(self, id_pesquisa: int, **mudancas: Any) -> Pesquisa | None:
        if not mudancas or not mudancas.keys() <= EDITAVEIS:
            raise DadosInvalidos("Nenhum campo válido informado para atualização.")

        sets = sql.SQL(", ").join(
            sql.SQL("{} = {}").format(sql.Identifier(col), sql.Placeholder(col))
            for col in mudancas
        )
        query = sql.SQL(
            """
            UPDATE Pesquisa
            SET {}
            WHERE id_pesquisa = %(id_pesquisa)s
            RETURNING
                id_pesquisa,
                titulo,
                ano_publicacao,
                orientador,
                resumo,
                categoria::TEXT AS categoria,
                status_submissao::TEXT AS status_submissao,
                id_universidade
            """
        ).format(sets)

        with self.conn.cursor(row_factory=self._rf_pesquisa) as cur:
            cur.execute(query, {**mudancas, "id_pesquisa": id_pesquisa})
            return cur.fetchone()

    def possui_analise(self, id_pesquisa: int) -> bool:
        linha = self.conn.execute(
            sql_de("pesquisa_possui_analise"),
            {"id_pesquisa": id_pesquisa},
        ).fetchone()

        return linha is not None

    def remover(self, id_pesquisa: int) -> bool:
        linha = self.conn.execute(
            sql_de("pesquisa_remover"),
            {"id_pesquisa": id_pesquisa},
        ).fetchone()
        return linha is not None

    def bloquear_para_analise(self, id_pesquisa: int) -> str | None:
        linha = self.conn.execute(
            sql_de("pesquisa_bloquear_para_analise"),
            {"id_pesquisa": id_pesquisa},
        ).fetchone()
        return None if linha is None else linha[0]

    def registrar_analise(self, id_pesquisa: int, analise: AnaliseNova) -> Analise:
        params = {
            "id_pesquisa": id_pesquisa,
            "id_usuario": analise.id_usuario,
            "data_analise": analise.data_analise,
            "justificativa": analise.justificativa,
        }
        with self.conn.cursor(row_factory=self._rf_analise) as cur:
            cur.execute(sql_de("pesquisa_inserir_analise"), params)
            criada = cur.fetchone()
            assert criada is not None
            return criada

    def atualizar_status(self, id_pesquisa: int, status_submissao: str) -> None:
        self.conn.execute(
            sql_de("pesquisa_atualizar_status"),
            {"id_pesquisa": id_pesquisa, "status_submissao": status_submissao},
        )