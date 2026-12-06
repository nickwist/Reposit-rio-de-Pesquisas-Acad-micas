DELETE FROM Pesquisa
WHERE id_pesquisa = %(id_pesquisa)s
RETURNING id_pesquisa;