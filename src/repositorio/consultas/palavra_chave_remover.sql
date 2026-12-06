DELETE FROM palavra_chave
WHERE id_chave = %(id_chave)s
RETURNING id_chave;