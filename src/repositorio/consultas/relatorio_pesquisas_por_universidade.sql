SELECT
    u.id_universidade,
    u.nome AS universidade,
    COUNT(p.id_pesquisa) AS total_pesquisas
FROM universidade u
LEFT JOIN pesquisa p
    ON p.id_universidade = u.id_universidade
GROUP BY
    u.id_universidade,
    u.nome
HAVING COUNT(p.id_pesquisa) >= 1
ORDER BY total_pesquisas DESC;