-- ajustes foram necessários, vão sendo explicitados ao longo do esquema atualizado

-- ajuste: chaves substitutas com GENERATED ALWAYS AS IDENTITY
-- Os comandos manuais "CREATE SEQUENCE seq_..." foram removidos;
-- As sequências agora são gerenciadas automaticamente pelo próprio PostgreSQL na definição das chaves primárias de cada tabela.

-- ajuste: tipos enumerados (ENUM)
-- Substituição de texto livre (VARCHAR) por tipos ENUM para atributos de domínio fixo.
CREATE TYPE categoria_pesquisa AS ENUM (
    'Artigo',
    'TCC',
    'Resumo Estendido',
    'Relatório',
    'Dissertação',
    'Tese'
);

CREATE TYPE status_submissao_pesquisa AS ENUM (
    'Pendente',
    'Em Análise',
    'Aprovada',
    'Rejeitada'
);

CREATE TABLE Usuario (
    --ajuste: Chave substituta com GENERATED ALWAYS AS IDENTITY
    id_usuario INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nome VARCHAR(255) NOT NULL,

    -- ajuste: Restrições UNIQUE e CHECK
    -- Impede e-mails duplicados e valida o formato básico de endereço de e-mail.
    email VARCHAR(255) NOT NULL UNIQUE CHECK (email LIKE '%_@__%.__%'),

    -- ajuste: CHECK de tamanho mínimo para impedir senhas em texto puro
    -- Exige ao menos 60 caracteres, compatível com hashes criptográficos (ex.: SHA-256 = 64 chars).
    senha VARCHAR(255) NOT NULL CHECK (CHAR_LENGTH(senha) >= 60)
);

CREATE TABLE Universidade (
    -- ajuste: Chave substituta com GENERATED ALWAYS AS IDENTITY
    id_universidade INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    -- ajuste: Restrição UNIQUE] Evita cadastro duplicado da mesma instituição.
    nome VARCHAR(255) NOT NULL UNIQUE,
    endereco VARCHAR(255)
);

CREATE TABLE Area (
    -- ajuste: Chave substituta com GENERATED ALWAYS AS IDENTITY
    id_area INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    -- ajuste: Restrição UNIQUE] Evita áreas do conhecimento duplicadas.
    nome_area VARCHAR(255) NOT NULL UNIQUE
);

CREATE TABLE Palavra_Chave (
    -- ajuste: Chave substituta com GENERATED ALWAYS AS IDENTITY
    id_chave INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    palavra VARCHAR(255) NOT NULL UNIQUE
);

CREATE TABLE Pesquisa (
    -- ajuste: Chave substituta com GENERATED ALWAYS AS IDENTITY
    id_pesquisa INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    titulo VARCHAR(255) NOT NULL,

    -- ajuste: Restrição CHECK em ano_publicacao
    -- Garante um intervalo válido para o ano de publicação da pesquisa.
    ano_publicacao INTEGER NOT NULL CHECK (
        ano_publicacao >= 1900
        AND ano_publicacao <= EXTRACT(YEAR FROM CURRENT_DATE)::INTEGER + 1
    ),
    orientador VARCHAR(255),
    resumo TEXT,

    -- ajuste: Uso dos tipos enumerados (ENUM) na tabela Pesquisa
    categoria categoria_pesquisa NOT NULL,
    status_submissao status_submissao_pesquisa NOT NULL DEFAULT 'Pendente',

    id_universidade INTEGER NOT NULL,
    FOREIGN KEY (id_universidade)
        REFERENCES Universidade(id_universidade)
);

CREATE TABLE Admin (
    id_usuario INTEGER PRIMARY KEY,
    FOREIGN KEY (id_usuario)
        REFERENCES Usuario(id_usuario)
);

CREATE TABLE Discente (
    id_usuario INTEGER PRIMARY KEY,
    curso VARCHAR(255) NOT NULL,
    id_universidade INTEGER NOT NULL,
    FOREIGN KEY (id_usuario)
        REFERENCES Usuario(id_usuario),
    FOREIGN KEY (id_universidade)
        REFERENCES Universidade(id_universidade)
);

CREATE TABLE Analisa (
    id_pesquisa INTEGER PRIMARY KEY,
    id_usuario INTEGER NOT NULL,
    data_analise DATE NOT NULL,
    justificativa VARCHAR(255),
    FOREIGN KEY (id_pesquisa)
        REFERENCES Pesquisa(id_pesquisa),
    FOREIGN KEY (id_usuario)
        REFERENCES Admin(id_usuario)
);

CREATE TABLE Escreve (
    id_usuario INTEGER,
    id_pesquisa INTEGER,
    PRIMARY KEY (id_usuario, id_pesquisa),
    FOREIGN KEY (id_usuario)
        REFERENCES Discente(id_usuario),
    FOREIGN KEY (id_pesquisa)
        REFERENCES Pesquisa(id_pesquisa)
);

CREATE TABLE Contempla (
    id_pesquisa INTEGER,
    id_area INTEGER,
    PRIMARY KEY (id_pesquisa, id_area),
    FOREIGN KEY (id_pesquisa)
        REFERENCES Pesquisa(id_pesquisa),
    FOREIGN KEY (id_area)
        REFERENCES Area(id_area)
);

CREATE TABLE Relativo_a (
    id_chave INTEGER,
    id_pesquisa INTEGER,
    PRIMARY KEY (id_chave, id_pesquisa),
    FOREIGN KEY (id_chave)
        REFERENCES Palavra_Chave(id_chave),
    FOREIGN KEY (id_pesquisa)
        REFERENCES Pesquisa(id_pesquisa)
);


-- =====================================================================
-- REQUISITO d) Visão (View)
-- =====================================================================

CREATE VIEW vw_catalogo_pesquisas AS
SELECT
    p.id_pesquisa,
    p.titulo,
    p.categoria,
    p.ano_publicacao,
    p.orientador,
    p.resumo,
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
-- [ajuste: Remoção de junção desnecessária com Discente
-- Como nenhuma coluna ou filtro de Discente é usado, Escreve liga-se diretamente a Usuario.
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
    p.ano_publicacao,
    p.orientador,
    p.resumo,
    p.status_submissao,
    u.nome;


-- =====================================================================
-- REQUISITO e) Usuários e Controle de Acesso (DCL)
-- =====================================================================

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_roles WHERE rolname = 'usuario_admin'
    ) THEN
        CREATE ROLE usuario_admin WITH LOGIN PASSWORD 'SenhaAdmin123';
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_roles WHERE rolname = 'usuario_leitor'
    ) THEN
        CREATE ROLE usuario_leitor WITH LOGIN PASSWORD 'SenhaLeitor123';
    END IF;
END
$$;

GRANT CONNECT ON DATABASE repositorio_academico TO usuario_admin;
GRANT CONNECT ON DATABASE repositorio_academico TO usuario_leitor;

GRANT USAGE, CREATE ON SCHEMA public TO usuario_admin;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO usuario_admin;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO usuario_admin;

GRANT USAGE ON SCHEMA public TO usuario_leitor;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO usuario_leitor;

ALTER SCHEMA public OWNER TO usuario_admin;

-- ajuste 3: Transferência de propriedade dos tipos ENUM criados
ALTER TYPE public.categoria_pesquisa OWNER TO usuario_admin;
ALTER TYPE public.status_submissao_pesquisa OWNER TO usuario_admin;

-- ajuste 1: Propriedade das tabelas e das sequências IDENTITY
-- Ao alterar o OWNER da tabela, o PostgreSQL transfere automaticamente o OWNER
-- da sequência IDENTITY vinculada, dispensando comandos "ALTER SEQUENCE ... OWNER".
ALTER TABLE public.usuario OWNER TO usuario_admin;
ALTER TABLE public.universidade OWNER TO usuario_admin;
ALTER TABLE public.area OWNER TO usuario_admin;
ALTER TABLE public.palavra_chave OWNER TO usuario_admin;
ALTER TABLE public.pesquisa OWNER TO usuario_admin;
ALTER TABLE public.admin OWNER TO usuario_admin;
ALTER TABLE public.discente OWNER TO usuario_admin;
ALTER TABLE public.analisa OWNER TO usuario_admin;
ALTER TABLE public.escreve OWNER TO usuario_admin;
ALTER TABLE public.contempla OWNER TO usuario_admin;
ALTER TABLE public.relativo_a OWNER TO usuario_admin;

ALTER VIEW public.vw_catalogo_pesquisas OWNER TO usuario_admin;

ALTER DEFAULT PRIVILEGES
FOR ROLE usuario_admin
IN SCHEMA public
GRANT SELECT ON TABLES TO usuario_leitor;

REVOKE CONNECT ON DATABASE postgres FROM usuario_admin, usuario_leitor;