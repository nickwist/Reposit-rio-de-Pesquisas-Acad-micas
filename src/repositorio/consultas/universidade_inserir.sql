INSERT INTO universidade (nome, endereco)
VALUES (%(nome)s, %(endereco)s)
RETURNING id_universidade, nome, endereco;