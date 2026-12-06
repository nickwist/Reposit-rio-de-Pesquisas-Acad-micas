INSERT INTO palavra_chave (palavra)
VALUES (%(palavra)s)
RETURNING id_chave, palavra;