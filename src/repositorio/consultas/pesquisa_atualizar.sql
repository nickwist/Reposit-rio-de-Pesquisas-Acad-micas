UPDATE Pesquisa
SET
    titulo = CASE WHEN %(atualizar_titulo)s THEN %(titulo)s ELSE titulo END,
    ano_publicacao = CASE WHEN %(atualizar_ano_publicacao)s THEN %(ano_publicacao)s ELSE ano_publicacao END,
    orientador = CASE WHEN %(atualizar_orientador)s THEN %(orientador)s ELSE orientador END,
    resumo = CASE WHEN %(atualizar_resumo)s THEN %(resumo)s ELSE resumo END,
    categoria = CASE WHEN %(atualizar_categoria)s THEN %(categoria)s ELSE categoria END,
    id_universidade = CASE WHEN %(atualizar_id_universidade)s THEN %(id_universidade)s ELSE id_universidade END
WHERE id_pesquisa = %(id_pesquisa)s
RETURNING
    id_pesquisa,
    titulo,
    ano_publicacao,
    orientador,
    resumo,
    categoria::TEXT AS categoria,
    status_submissao::TEXT AS status_submissao,
    id_universidade;