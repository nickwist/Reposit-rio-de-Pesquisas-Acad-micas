UPDATE universidade
SET nome = %(nome)s,
    endereco = %(endereco)s
WHERE id_universidade = %(id_universidade)s
RETURNING id_universidade, nome, endereco;