from psycopg import Connection, errors

from repositorio.dto import (
    Analise,
    AnaliseNova,
    CatalogoPesquisa,
    Pesquisa,
    PesquisaAlteracao,
    PesquisaNova,
)
from repositorio.erros import NaoEncontrado, ReferenciaInvalida, RegraViolada, traduzir
from repositorio.repositorios.pesquisa import PesquisaRepositorio


class PesquisaServico:
    def __init__(self, conn: Connection) -> None:
        self.conn = conn
        self.repo = PesquisaRepositorio(conn)

    def criar(self, nova: PesquisaNova) -> CatalogoPesquisa:
        """Transação de negócio: cadastra a pesquisa e vincula autores, áreas e palavras-chave."""
        try:
            with self.conn.transaction():
                pesquisa = self.repo.inserir(nova)
                self.repo.vincular_autores(pesquisa.id_pesquisa, nova.autores_ids)
                self.repo.vincular_areas(pesquisa.id_pesquisa, nova.areas_ids)
                self.repo.vincular_palavras_chave(
                    pesquisa.id_pesquisa, nova.palavras_chave_ids
                )
        except errors.IntegrityError as e:
            raise traduzir(e) from e

        catalogo = self.repo.obter_catalogo_por_id(pesquisa.id_pesquisa)
        assert catalogo is not None
        return catalogo

    def obter(self, id_pesquisa: int) -> CatalogoPesquisa:
        pesquisa = self.repo.obter_catalogo_por_id(id_pesquisa)
        if pesquisa is None:
            raise NaoEncontrado("Pesquisa", id_pesquisa)
        return pesquisa

    def listar(
        self,
        *,
        titulo: str | None = None,
        categoria: str | None = None,
        status_submissao: str | None = None,
        universidade: str | None = None,
        limite: int = 20,
        offset: int = 0,
    ) -> list[CatalogoPesquisa]:
        return self.repo.listar_catalogo(
            titulo=titulo,
            categoria=categoria,
            status_submissao=status_submissao,
            universidade=universidade,
            limite=limite,
            offset=offset,
        )

    def atualizar(self, id_pesquisa: int, alteracao: PesquisaAlteracao) -> Pesquisa:
        mudancas = alteracao.model_dump(exclude_unset=True)
        try:
            with self.conn.transaction():
                atualizada = self.repo.atualizar(id_pesquisa, **mudancas)
                if atualizada is None:
                    raise NaoEncontrado("Pesquisa", id_pesquisa)
                return atualizada
        except errors.IntegrityError as e:
            raise traduzir(e) from e

    def remover(self, id_pesquisa: int) -> None:
        try:
            with self.conn.transaction():
                possui_analise = self.conn.execute(
                    "SELECT 1 FROM Analisa WHERE id_pesquisa = %s",
                    (id_pesquisa,),
                ).fetchone()

                if possui_analise:
                    raise ReferenciaInvalida(
                        "Não é possível remover uma pesquisa que já foi analisada."
                    )

                removida = self.repo.remover(id_pesquisa)
                if not removida:
                    raise NaoEncontrado("Pesquisa", id_pesquisa)

        except errors.IntegrityError as e:
            raise traduzir(e) from e

    def analisar(self, id_pesquisa: int, analise: AnaliseNova) -> Analise:
        """Transação de negócio com bloqueio FOR UPDATE para avaliação de submissão."""
        try:
            with self.conn.transaction():
                status_atual = self.repo.bloquear_para_analise(id_pesquisa)
                if status_atual is None:
                    raise NaoEncontrado("Pesquisa", id_pesquisa)

                if status_atual in ("Aprovada", "Rejeitada"):
                    raise RegraViolada(
                        f"Pesquisa já finalizada com status '{status_atual}' e não pode ser reanalisada."
                    )

                registro = self.repo.registrar_analise(id_pesquisa, analise)
                self.repo.atualizar_status(id_pesquisa, analise.status_submissao)
                return registro
        except errors.IntegrityError as e:
            raise traduzir(e) from e