INSERT INTO Analisa (
    id_pesquisa,
    id_usuario,
    data_analise,
    justificativa
)
VALUES (
    %(id_pesquisa)s,
    %(id_usuario)s,
    %(data_analise)s,
    %(justificativa)s
)
RETURNING
    id_pesquisa,
    id_usuario,
    data_analise,
    justificativa;