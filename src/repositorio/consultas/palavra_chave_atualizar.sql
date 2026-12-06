UPDATE palavra_chave
SET palavra = %(palavra)s
WHERE id_chave = %(id_chave)s
RETURNING id_chave, palavra;