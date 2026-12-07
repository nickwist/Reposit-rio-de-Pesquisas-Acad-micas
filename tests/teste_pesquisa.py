import pytest

from repositorio.db import criar_pool
from repositorio.dto import AnaliseNova, PesquisaAlteracao, PesquisaNova
from repositorio.erros import NaoEncontrado, ReferenciaInvalida, RegraViolada
from repositorio.servico.pesquisa import PesquisaServico


def test_crud_e_transacoes_pesquisa() -> None:
    pool = criar_pool(min_size=1)
    try:
        with pool.connection() as conn:
            servico = PesquisaServico(conn)

            univ_row = conn.execute("SELECT id_universidade FROM Universidade LIMIT 1").fetchone()
            discente_row = conn.execute("SELECT id_usuario FROM Discente LIMIT 1").fetchone()
            area_row = conn.execute("SELECT id_area FROM Area LIMIT 1").fetchone()
            chave_row = conn.execute("SELECT id_chave FROM Palavra_Chave LIMIT 1").fetchone()
            assert univ_row and discente_row and area_row and chave_row

            # 1. Criação com transação multi-tabela (Pesquisa + Escreve + Contempla + Relativo_a)
            nova = PesquisaNova(
                titulo="Teste Automatizado de Banco",
                ano_publicacao=2026,
                orientador="Profa. Dra. Teste",
                resumo="Resumo de teste.",
                categoria="Artigo",
                id_universidade=univ_row[0],
                autores_ids=[discente_row[0]],
                areas_ids=[area_row[0]],
                palavras_chave_ids=[chave_row[0]],
            )
            criada = servico.criar(nova)
            assert criada.id_pesquisa > 0
            assert criada.status_submissao == "Pendente"
            assert criada.autores is not None

            # 2. Leitura e listagem filtrada
            buscada = servico.obter(criada.id_pesquisa)
            assert buscada.titulo == "Teste Automatizado de Banco"

            filtradas = servico.listar(titulo="Teste Automatizado", categoria="Artigo")
            assert any(p.id_pesquisa == criada.id_pesquisa for p in filtradas)

            # 3. Atualização parcial
            atualizada = servico.atualizar(
                criada.id_pesquisa,
                PesquisaAlteracao(titulo="Título Atualizado via PATCH"),
            )
            assert atualizada.titulo == "Título Atualizado via PATCH"

            # 4. Transação de análise por Admin
            admin_row = conn.execute("SELECT id_usuario FROM Admin LIMIT 1").fetchone()
            assert admin_row is not None
            admin_id = admin_row[0]

            analise = servico.analisar(
                criada.id_pesquisa,
                AnaliseNova(
                    id_usuario=admin_id,
                    status_submissao="Aprovada",
                    justificativa="Aprovada no teste.",
                ),
            )
            assert analise.id_pesquisa == criada.id_pesquisa
            assert servico.obter(criada.id_pesquisa).status_submissao == "Aprovada"

            # 5. Bloqueio de reanálise (RegraViolada)
            with pytest.raises(RegraViolada):
                servico.analisar(
                    criada.id_pesquisa,
                    AnaliseNova(
                        id_usuario=admin_id,
                        status_submissao="Rejeitada",
                        justificativa="Tentativa inválida.",
                    ),
                )

            # 6. Remoção respeita integridade referencial (ReferenciaInvalida)
            with pytest.raises(ReferenciaInvalida):
                servico.remover(criada.id_pesquisa)

            # Limpeza dos vínculos para deixar o banco exatamente como estava
            with conn.transaction():
                conn.execute("DELETE FROM Analisa WHERE id_pesquisa = %s", (criada.id_pesquisa,))
                conn.execute("DELETE FROM Escreve WHERE id_pesquisa = %s", (criada.id_pesquisa,))
                conn.execute("DELETE FROM Contempla WHERE id_pesquisa = %s", (criada.id_pesquisa,))
                conn.execute("DELETE FROM Relativo_a WHERE id_pesquisa = %s", (criada.id_pesquisa,))
            servico.remover(criada.id_pesquisa)

            with pytest.raises(NaoEncontrado):
                servico.obter(criada.id_pesquisa)
    finally:
        pool.close()


def test_rollback_transacao_submissao_invalida() -> None:
    pool = criar_pool(min_size=1)
    try:
        with pool.connection() as conn:
            servico = PesquisaServico(conn)
            univ_row = conn.execute("SELECT id_universidade FROM Universidade LIMIT 1").fetchone()
            assert univ_row is not None
            antes = len(servico.listar(titulo="Pesquisa Órfã Rollback"))

            # Discente inexistente (999999) deve reverter a inserção em Pesquisa
            with pytest.raises(ReferenciaInvalida):
                servico.criar(
                    PesquisaNova(
                        titulo="Pesquisa Órfã Rollback",
                        ano_publicacao=2026,
                        categoria="TCC",
                        id_universidade=univ_row[0],
                        autores_ids=[999999],
                    )
                )

            depois = len(servico.listar(titulo="Pesquisa Órfã Rollback"))
            assert depois == antes
    finally:
        pool.close()

### uv run pytest tests/teste_*.py