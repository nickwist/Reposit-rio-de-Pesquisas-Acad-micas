SELECT
    categoria,
    COUNT(id_pesquisa) AS total_pesquisas
FROM pesquisa
GROUP BY categoria
ORDER BY total_pesquisas DESC;