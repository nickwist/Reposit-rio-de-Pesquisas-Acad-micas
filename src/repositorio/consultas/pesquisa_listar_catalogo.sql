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
WHERE
    (%(titulo)s::text IS NULL OR titulo ILIKE %(titulo)s ESCAPE E'\\')
    AND (%(categoria)s::text IS NULL OR categoria::text = %(categoria)s)
    AND (%(status)s::text IS NULL OR status_submissao::text = %(status)s)
    AND (%(univ)s::text IS NULL OR universidade ILIKE %(univ)s ESCAPE E'\\')
ORDER BY ano_publicacao DESC, id_pesquisa ASC
LIMIT %(lim)s OFFSET %(off)s;