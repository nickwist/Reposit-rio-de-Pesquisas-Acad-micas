from repositorio.db import criar_pool
from repositorio.servico.relatorios import RelatoriosServico


def test_relatorios():
    pool = criar_pool()

    try:
        with pool.connection() as conn:
            service = RelatoriosServico(conn)

            # Relatório por universidade
            universidades = service.pesquisas_por_universidade()

            assert isinstance(universidades, list)

            if universidades:
                assert "universidade" in universidades[0]
                assert "total_pesquisas" in universidades[0]

            # Relatório por categoria
            categorias = service.pesquisas_por_categoria()

            assert isinstance(categorias, list)

            if categorias:
                assert "categoria" in categorias[0]
                assert "total_pesquisas" in categorias[0]

    finally:
        pool.close()
