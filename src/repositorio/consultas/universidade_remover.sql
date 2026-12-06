DELETE FROM universidade
WHERE id_universidade = %(id_universidade)s
RETURNING id_universidade;