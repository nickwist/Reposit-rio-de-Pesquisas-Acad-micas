SELECT id_universidade, nome, endereco
FROM universidade
WHERE id_universidade = %(id_universidade)s;