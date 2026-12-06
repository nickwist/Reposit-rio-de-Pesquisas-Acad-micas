SELECT status_submissao::TEXT AS status_submissao
FROM Pesquisa
WHERE id_pesquisa = %(id_pesquisa)s
FOR UPDATE;