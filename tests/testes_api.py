from fastapi.testclient import TestClient

from repositorio.api import app


def test_endpoints_leitura_e_relatorios() -> None:
    with TestClient(app) as client:
        r_raiz = client.get("/")
        assert r_raiz.status_code == 200

        r_pesq = client.get("/pesquisas")
        assert r_pesq.status_code == 200
        assert isinstance(r_pesq.json(), list)

        r_rel_univ = client.get("/relatorios/pesquisas-por-universidade")
        assert r_rel_univ.status_code == 200

        r_rel_cat = client.get("/relatorios/pesquisas-por-categoria")
        assert r_rel_cat.status_code == 200


def test_validacao_pydantic_422() -> None:
    with TestClient(app) as client:
        resposta = client.post(
            "/pesquisas",
            json={
                "titulo": "",
                "ano_publicacao": 1800,
                "categoria": "Invalida",
                "id_universidade": 0,
            },
        )
        assert resposta.status_code == 422
        corpo = resposta.json()
        assert "erros" in corpo
        assert any("titulo:" in msg for msg in corpo["erros"])


def test_ciclo_completo_pesquisa_e_analise_via_api() -> None:
    with TestClient(app) as client:
        with app.state.banco.conexao() as conn:
            univ_id = conn.execute("SELECT id_universidade FROM Universidade LIMIT 1").fetchone()[0]
            discente_id = conn.execute("SELECT id_usuario FROM Discente LIMIT 1").fetchone()[0]
            admin_id = conn.execute("SELECT id_usuario FROM Admin LIMIT 1").fetchone()[0]

        # 1. Criação (201)
        r_criar = client.post(
            "/pesquisas",
            json={
                "titulo": "API FastAPI Teste Integração",
                "ano_publicacao": 2026,
                "categoria": "Artigo",
                "id_universidade": univ_id,
                "autores_ids": [discente_id],
            },
        )
        assert r_criar.status_code == 201
        id_pesquisa = r_criar.json()["id_pesquisa"]

        # 2. Atualização parcial (200)
        r_patch = client.patch(
            f"/pesquisas/{id_pesquisa}",
            json={"titulo": "API FastAPI Título Alterado"},
        )
        assert r_patch.status_code == 200
        assert r_patch.json()["titulo"] == "API FastAPI Título Alterado"

        # 3. Análise por Admin (201) e bloqueio de reanálise (422)
        r_analise = client.post(
            f"/pesquisas/{id_pesquisa}/analise",
            json={
                "id_usuario": admin_id,
                "status_submissao": "Aprovada",
                "justificativa": "Validada via API.",
            },
        )
        assert r_analise.status_code == 201

        r_reanalise = client.post(
            f"/pesquisas/{id_pesquisa}/analise",
            json={
                "id_usuario": admin_id,
                "status_submissao": "Rejeitada",
            },
        )
        assert r_reanalise.status_code == 422

        # 4. Remoção bloqueada por FK (409)
        r_del_bloqueado = client.delete(f"/pesquisas/{id_pesquisa}")
        assert r_del_bloqueado.status_code == 409

        # Limpeza dos vínculos e remoção definitiva (204 -> 404)
        with app.state.banco.conexao() as conn:
            with conn.transaction():
                conn.execute("DELETE FROM Analisa WHERE id_pesquisa = %s", (id_pesquisa,))
                conn.execute("DELETE FROM Escreve WHERE id_pesquisa = %s", (id_pesquisa,))

        r_del = client.delete(f"/pesquisas/{id_pesquisa}")
        assert r_del.status_code == 204

        r_get_404 = client.get(f"/pesquisas/{id_pesquisa}")
        assert r_get_404.status_code == 404


def test_rollback_fk_invalida_409() -> None:
    with TestClient(app) as client:
        with app.state.banco.conexao() as conn:
            univ_id = conn.execute("SELECT id_universidade FROM Universidade LIMIT 1").fetchone()[0]

        r = client.post(
            "/pesquisas",
            json={
                "titulo": "Pesquisa Rollback API",
                "ano_publicacao": 2026,
                "categoria": "TCC",
                "id_universidade": univ_id,
                "autores_ids": [999999],
            },
        )
        assert r.status_code == 409