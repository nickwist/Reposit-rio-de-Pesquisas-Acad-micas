--ajustes foram necessários, vão sendo explicitados ao longo do povoamento de dados atualizado

-- ajuste: Remoção de IDs explícitos e chamadas setval()
-- Com GENERATED ALWAYS AS IDENTITY, os valores de chave primária são
-- gerados automaticamente pelo banco sem necessidade de informar o ID nem setval().
INSERT INTO Universidade (nome, endereco) VALUES
('Universidade Federal do Ceará', 'Fortaleza - CE'),              -- id = 1
('Universidade de São Paulo', 'São Paulo - SP'),                  -- id = 2
('Universidade Federal do Rio de Janeiro', 'Rio de Janeiro - RJ'), -- id = 3
('Universidade de Brasília', 'Brasília - DF'),                    -- id = 4
('Universidade Federal de Minas Gerais', 'Belo Horizonte - MG'),  -- id = 5
('Universidade Federal da Bahia', 'Salvador - BA'),               -- id = 6
('Universidade Federal de Pernambuco', 'Recife - PE'),            -- id = 7
('Universidade Federal do Paraná', 'Curitiba - PR'),              -- id = 8
('Universidade Federal do Pará', 'Belém - PA'),                   -- id = 9
('Universidade Estadual do Ceará', 'Fortaleza - CE');             -- id = 10

-- ajuste: Geração automática de IDs via IDENTITY
INSERT INTO Area (nome_area) VALUES
('Ciências Exatas e da Terra'),    -- id = 1
('Ciências Biológicas'),           -- id = 2
('Engenharias'),                   -- id = 3
('Ciências da Saúde'),             -- id = 4
('Ciências Agrárias'),             -- id = 5
('Ciências Sociais Aplicadas'),    -- id = 6
('Ciências Humanas'),              -- id = 7
('Linguística, Letras e Artes'),   -- id = 8
('Multidisciplinar'),              -- id = 9
('Ciência da Computação');         -- id = 10


INSERT INTO Palavra_Chave (palavra) VALUES
('inteligência artificial'),       -- id = 1
('educação'),                      -- id = 2
('sustentabilidade'),              -- id = 3
('desenvolvimento web'),           -- id = 4
('saúde mental'),                  -- id = 5
('segurança da informação'),       -- id = 6
('agricultura sustentável'),       -- id = 7
('inclusão digital'),              -- id = 8
('energias renováveis'),           -- id = 9
('robótica');                      -- id = 10

-- ajuste: Senhas armazenadas com hash criptográfico em vez de texto puro
-- Utiliza a função nativa sha256() do PostgreSQL codificada em hexadecimal (64 caracteres),
-- atendendo também ao CHECK (CHAR_LENGTH(senha) >= 60) da tabela Usuario.
INSERT INTO Usuario (nome, email, senha) VALUES
('Nickolas Rodrigues', 'nick@email.com',      encode(sha256('Nick#2026!admin'::bytea), 'hex')), -- id = 1
('Jenifer Carolina',   'jenifer@email.com',   encode(sha256('Jeni#2026!admin'::bytea), 'hex')), -- id = 2
('Mariane Liberato',   'mariane@email.com',   encode(sha256('Mari#2026!admin'::bytea), 'hex')), -- id = 3
('Camila Santos',      'camila@email.com',    encode(sha256('Cami#2026!admin'::bytea), 'hex')), -- id = 4
('Nayra Kethlyn',      'nayra@email.com',     encode(sha256('Nayr#2026!admin'::bytea), 'hex')), -- id = 5
('Gilvan Cordeiro',    'gilvan@email.com',    encode(sha256('Gilv#2026!admin'::bytea), 'hex')), -- id = 6
('Henrique Oliveira',  'henrique@email.com',  encode(sha256('Henr#2026!admin'::bytea), 'hex')), -- id = 7
('Nicole Cristolfe',   'nicole@email.com',    encode(sha256('Nico#2026!admin'::bytea), 'hex')), -- id = 8
('Nicolas Costa',      'nicolas@email.com',   encode(sha256('Ncls#2026!admin'::bytea), 'hex')), -- id = 9
('Ariel Andrade',      'ariel@email.com',     encode(sha256('Arie#2026!admin'::bytea), 'hex')), -- id = 10
('Lucas Willian',      'lucas@email.com',     encode(sha256('Luca#2026!disc'::bytea), 'hex')),  -- id = 11
('Laura Lobo',         'laura@email.com',     encode(sha256('Laur#2026!disc'::bytea), 'hex')),  -- id = 12
('Pedro Henrique',     'pedro@email.com',     encode(sha256('Pedr#2026!disc'::bytea), 'hex')),  -- id = 13
('Mariana Alves',      'mariana@email.com',   encode(sha256('Mrna#2026!disc'::bytea), 'hex')),  -- id = 14
('Gabriela Souza',     'gabriela@email.com',  encode(sha256('Gabr#2026!disc'::bytea), 'hex')),  -- id = 15
('Rafael Lima',        'rafael@email.com',    encode(sha256('Rafa#2026!disc'::bytea), 'hex')),  -- id = 16
('Beatriz Costa',      'beatriz@email.com',   encode(sha256('Beat#2026!disc'::bytea), 'hex')),  -- id = 17
('Thiago Martins',     'thiago@email.com',    encode(sha256('Thia#2026!disc'::bytea), 'hex')),  -- id = 18
('Isabela Rocha',      'isabela@email.com',   encode(sha256('Isab#2026!disc'::bytea), 'hex')),  -- id = 19
('Matheus Ferreira',   'matheus@email.com',   encode(sha256('Math#2026!disc'::bytea), 'hex'));  -- id = 20

INSERT INTO Admin (id_usuario) VALUES
(1), (2), (3), (4), (5), (6), (7), (8), (9), (10);

INSERT INTO Discente (id_usuario, curso, id_universidade) VALUES
(11, 'Engenharia de Software', 1),
(12, 'Ciência da Computação',  2),
(13, 'Engenharia Civil',       3),
(14, 'Medicina',               4),
(15, 'Direito',                5),
(16, 'Sistemas de Informação', 1),
(17, 'Administração',          2),
(18, 'Engenharia Elétrica',    6),
(19, 'Psicologia',             9),
(20, 'Design',                10);

-- ajuste: Dados não triviais com cardinalidade 1:N variada
-- Em vez de 1 pesquisa por universidade, agora temos 15 pesquisas distribuídas de forma desigual:
-- UFC (id=1): 4 pesquisas | USP (id=2): 3 | UFRJ (id=3) e UnB (id=4): 2 cada |
-- UFMG (5), UFBA (6), UFPE (7), UFPR (8): 1 cada | UFPA (9) e UECE (10): 0 pesquisas.
INSERT INTO Pesquisa (titulo, ano_publicacao, orientador, resumo, categoria, status_submissao, id_universidade) VALUES
('Inteligência Artificial na Educação',            2024, 'Prof. João Mendes',   'Estudo sobre o uso de IA no ensino superior.',                     'Artigo',           'Aprovada',   1), -- id = 1
('Sustentabilidade nas Cidades',                   2023, 'Profa. Maria Costa',  'Análise de práticas sustentáveis em centros urbanos.',             'TCC',              'Aprovada',   2), -- id = 2
('Desenvolvimento de Aplicações Web',              2025, 'Prof. Carlos Lima',   'Estudo sobre tecnologias modernas para aplicações web.',           'Resumo Estendido', 'Rejeitada',  3), -- id = 3
('Saúde Mental Universitária',                     2024, 'Profa. Ana Ribeiro',  'Pesquisa sobre saúde mental de estudantes universitários.',        'Artigo',           'Aprovada',   4), -- id = 4
('Segurança da Informação em Nuvem',               2023, 'Prof. Pedro Alves',   'Análise de mecanismos de proteção de dados em ambientes cloud.',   'Relatório',        'Rejeitada',  5), -- id = 5
('Agricultura Sustentável no Semiárido',           2025, 'Profa. Julia Martins','Estudo de técnicas agrícolas adaptadas ao semiárido.',             'TCC',              'Aprovada',   1), -- id = 6
('Inclusão Digital no Brasil',                     2024, 'Prof. Lucas Ferreira','Análise do acesso à tecnologia no território brasileiro.',         'Artigo',           'Aprovada',   7), -- id = 7
('Energias Renováveis e Smart Grids',              2022, 'Profa. Beatriz Souza','Estudo sobre fontes alternativas e redes inteligentes.',           'Dissertação',      'Rejeitada',  6), -- id = 8
('Literatura Brasileira Contemporânea',            2023, 'Prof. Rafael Gomes',  'Análise de obras literárias brasileiras contemporâneas.',          'Artigo',           'Aprovada',   8), -- id = 9
('Robótica Colaborativa na Indústria',             2025, 'Profa. Camila Rocha', 'Aplicações da robótica em processos industriais automatizados.',   'Relatório',        'Aprovada',   2), -- id = 10
('Aprendizado de Máquina Aplicado à Saúde',        2025, 'Prof. João Mendes',   'Modelos preditivos para triagem clínica hospitalar.',              'Dissertação',      'Aprovada',   1), -- id = 11
('Governança de Dados Públicos',                   2024, 'Profa. Maria Costa',  'Transparência e interoperabilidade em portais governamentais.',    'Artigo',           'Aprovada',   2), -- id = 12
('Mobilidade Urbana e Transporte Limpo',           2024, 'Prof. Carlos Lima',   'Avaliação de emissões em corredores metropolitanos.',               'TCC',              'Aprovada',   3), -- id = 13
('Telemedicina na Atenção Básica',                 2026, 'Profa. Ana Ribeiro',  'Protocolos de atendimento remoto no SUS.',                         'Tese',             'Em Análise', 4), -- id = 14
('Visão Computacional no Monitoramento Agrícola',  2026, 'Profa. Julia Martins','Detecção de pragas por imagens aéreas com redes convolucionais.',  'Artigo',           'Pendente',   1); -- id = 15

-- ajuste: Dados não triviais com cardinalidade N:M variada
-- O administrador 1 analisou 3 pesquisas; o administrador 2 analisou 2;
-- e as pesquisas 14 ('Em Análise') e 15 ('Pendente') ainda não possuem parecer final.
INSERT INTO Analisa (id_pesquisa, id_usuario, data_analise, justificativa) VALUES
(1,  1, '2025-01-10', 'Pesquisa apresenta metodologia adequada.'),
(2,  2, '2025-01-12', 'Pesquisa relevante para a área.'),
(3,  3, '2025-01-15', 'Necessita de ajustes na metodologia.'),
(4,  1, '2025-01-18', 'Pesquisa apresenta boa fundamentação teórica.'),
(5,  4, '2025-01-20', 'Documentação incompleta na submissão.'),
(6,  2, '2025-01-22', 'Pesquisa adequada aos critérios do repositório.'),
(7,  5, '2025-01-25', 'Tema relevante e bem desenvolvido.'),
(8,  6, '2025-01-27', 'Necessita de revisão textual e metodológica.'),
(9,  7, '2025-01-29', 'Pesquisa apresenta conteúdo consistente.'),
(10, 1, '2025-02-01', 'Pesquisa aprovada após análise técnica.'),
(11, 8, '2025-02-03', 'Excelente rigor experimental e reprodutibilidade.'),
(12, 9, '2025-02-06', 'Contribuição relevante para políticas públicas.'),
(13, 10,'2025-02-08', 'Dados bem estruturados e conclusões sólidas.');

-- ajuste: Relacionamento N:M não trivial em Escreve (coautorias e discentes sem pesquisa)
-- Várias pesquisas possuem 2 coautores (ex.: pesquisas 1, 2, 5, 6, 8, 10, 11, 12),
-- e os discentes 19 e 20 não possuem pesquisas, tornando o filtro da Consulta 4 significativo.
INSERT INTO Escreve (id_usuario, id_pesquisa) VALUES
(11, 1), (16, 1),
(12, 2), (17, 2),
(13, 3),
(14, 4),
(15, 5), (11, 5),
(16, 6), (11, 6),
(17, 7),
(18, 8), (13, 8),
(14, 9),
(12, 10), (18, 10),
(11, 11), (14, 11),
(12, 12), (15, 12),
(13, 13),
(14, 14),
(16, 15);

-- ajuste: Relacionamento N:M não trivial em Contempla
-- Pesquisas multidisciplinares associadas a múltiplas áreas do conhecimento.
INSERT INTO Contempla (id_pesquisa, id_area) VALUES
(1,  10), (1,  7),
(2,  6),  (2,  9),
(3,  10),
(4,  4),  (4,  7),
(5,  10),
(6,  5),  (6,  9),
(7,  6),  (7,  10),
(8,  3),
(9,  8),
(10, 3),  (10, 10),
(11, 10), (11, 4),
(12, 6),
(13, 3),
(14, 4),
(15, 10), (15, 5);

-- ajuste: Relacionamento N:M não trivial em Relativo_a
INSERT INTO Relativo_a (id_chave, id_pesquisa) VALUES
(1, 1),  (2, 1),
(3, 2),
(4, 3),
(5, 4),  (2, 4),
(6, 5),
(7, 6),  (3, 6),
(8, 7),  (2, 7),
(9, 8),  (3, 8),
(10, 10),(1, 10),
(1, 11), (5, 11),
(6, 12),
(3, 13), (9, 13),
(1, 15), (7, 15);

UPDATE Universidade
SET endereco = 'Campus do Pici, Fortaleza - CE'
WHERE id_universidade = 1;

UPDATE Pesquisa
SET status_submissao = 'Aprovada'
WHERE id_pesquisa = 3;

UPDATE Analisa
SET data_analise = '2025-02-05',
    justificativa = 'Metodologia corrigida pelo discente e aprovada na reavaliação.'
WHERE id_pesquisa = 3;


-- =====================================================================
-- REQUISITO c) Consultas DQL
-- =====================================================================

-- Consulta 1: Catálogo completo de pesquisas com autores, universidade, áreas e palavras-chave
SELECT
    p.id_pesquisa,
    p.titulo,
    p.categoria,
    p.status_submissao,
    u.nome AS universidade,
    STRING_AGG(DISTINCT us.nome, ', ') AS autores,
    STRING_AGG(DISTINCT a.nome_area, ', ') AS areas,
    STRING_AGG(DISTINCT pc.palavra, ', ') AS palavras_chave
FROM Pesquisa p
INNER JOIN Universidade u
    ON p.id_universidade = u.id_universidade
LEFT JOIN Escreve e
    ON p.id_pesquisa = e.id_pesquisa
-- ajuste: Remoção de junção desnecessária com Discente
-- Nenhuma coluna ou filtro de Discente era utilizado; junção direta entre Escreve e Usuario.
LEFT JOIN Usuario us
    ON e.id_usuario = us.id_usuario
LEFT JOIN Contempla c
    ON p.id_pesquisa = c.id_pesquisa
LEFT JOIN Area a
    ON c.id_area = a.id_area
LEFT JOIN Relativo_a r
    ON p.id_pesquisa = r.id_pesquisa
LEFT JOIN Palavra_Chave pc
    ON r.id_chave = pc.id_chave
GROUP BY
    p.id_pesquisa,
    p.titulo,
    p.categoria,
    p.status_submissao,
    u.nome
ORDER BY p.titulo;

-- Consulta 2: Quantidade de pesquisas cadastradas por universidade
SELECT
    u.nome AS universidade,
    COUNT(p.id_pesquisa) AS quantidade_pesquisas
FROM Universidade u
LEFT JOIN Pesquisa p
    ON u.id_universidade = p.id_universidade
GROUP BY u.id_universidade, u.nome
-- ajuste: Remoção do "HAVING COUNT(p.id_pesquisa) >= 1"
-- Sem esse filtro, universidades com 0 pesquisas (UFPA e UECE) são preservadas
-- no resultado, tornando o LEFT JOIN funcionalmente necessário.
ORDER BY quantidade_pesquisas DESC, u.nome ASC;

-- Consulta 3: Histórico de análises realizadas pelos administradores e status atual da pesquisa
SELECT
    us.nome AS administrador,
    p.titulo AS pesquisa,
    p.status_submissao AS status,
    an.data_analise,
    an.justificativa
FROM Analisa an
-- ajuste: Remoção de junção desnecessária com Admin
-- Nenhuma coluna ou filtro de Admin era utilizado; junção direta entre Analisa e Usuario.
INNER JOIN Usuario us
    ON an.id_usuario = us.id_usuario
INNER JOIN Pesquisa p
    ON an.id_pesquisa = p.id_pesquisa
ORDER BY an.data_analise DESC;

-- Consulta 4: Discentes que possuem pesquisas cadastradas no sistema
SELECT
    us.nome AS discente,
    d.curso,
    u.nome AS universidade
FROM Discente d
INNER JOIN Usuario us
    ON d.id_usuario = us.id_usuario
INNER JOIN Universidade u
    ON d.id_universidade = u.id_universidade
WHERE d.id_usuario IN (
    SELECT e.id_usuario
    FROM Escreve e
)
ORDER BY us.nome;

-- Consulta 5: Áreas do conhecimento que possuem pelo menos duas pesquisas vinculadas
SELECT
    a.nome_area,
    COUNT(c.id_pesquisa) AS quantidade_pesquisas
FROM Area a
INNER JOIN Contempla c
    ON a.id_area = c.id_area
-- ajuste: Remoção de junção desnecessária com Pesquisa]
-- Como nenhuma coluna ou filtro de Pesquisa é utilizado, a contagem é feita
-- diretamente sobre a tabela associativa Contempla.
GROUP BY a.id_area, a.nome_area
HAVING COUNT(c.id_pesquisa) >= 2
ORDER BY quantidade_pesquisas DESC, a.nome_area ASC;

-- Consulta de verificação da Visão criada no Requisito d)
SELECT * FROM vw_catalogo_pesquisas;