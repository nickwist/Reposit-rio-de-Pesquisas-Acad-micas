from uuid import uuid4

import pytest

from repositorio.db import criar_pool
from repositorio.servico.palavra_chave import PalavraChaveServico

def test_crud_palavra_chave():
    pool = criar_pool()

    try:
        with pool.connection() as conn:
            service = PalavraChaveServico(conn)
            palavra = f"teste_{uuid4().hex[:8]}"

            # INSERT
            criada = service.inserir(palavra)
            id_chave = criada["id_chave"]

            assert criada["palavra"] == palavra

            # SELECT por ID
            encontrada = service.buscar_por_id(id_chave)
            assert encontrada["id_chave"] == id_chave

            # SELECT geral
            palavras = service.listar()
            assert any(p["id_chave"] == id_chave for p in palavras)

            # UPDATE
            atualizada = service.atualizar(
                id_chave, f"atualizada_{uuid4().hex[:8]}"
            )
            assert atualizada["id_chave"] == id_chave

            # DELETE
            removida = service.remover(id_chave)
            assert removida["id_chave"] == id_chave

            with pytest.raises(ValueError):
                service.buscar_por_id(id_chave)

    finally:
        pool.close()
