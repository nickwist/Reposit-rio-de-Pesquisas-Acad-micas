
from uuid import uuid4

import pytest

from repositorio.db import criar_pool
from repositorio.servico.universidade import UniversidadeServico


def test_crud_universidade():
    pool = criar_pool()

    try:
        with pool.connection() as conn:
            service = UniversidadeServico(conn)
            nome = f"Universidade Teste {uuid4().hex[:8]}"

            # INSERT
            criada = service.inserir(nome, "Endereço de teste")
            id_universidade = criada["id_universidade"]

            assert criada["nome"] == nome

            # SELECT por ID
            encontrada = service.buscar_por_id(id_universidade)
            assert encontrada["id_universidade"] == id_universidade

            # SELECT geral
            universidades = service.listar()
            assert any(
                u["id_universidade"] == id_universidade
                for u in universidades
            )

            # UPDATE
            atualizada = service.atualizar(
                id_universidade,
                "Universidade Atualizada",
                "Novo endereço"
            )
            assert atualizada["nome"] == "Universidade Atualizada"

            # DELETE
            removida = service.remover(id_universidade)
            assert removida["id_universidade"] == id_universidade

            with pytest.raises(ValueError):
                service.buscar_por_id(id_universidade)

    finally:
        pool.close()
