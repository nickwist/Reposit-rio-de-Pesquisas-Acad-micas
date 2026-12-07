from psycopg import errors


class ErroDominio(Exception):
    """Classe base para erros de negócio e integridade do domínio."""


class Duplicidade(ErroDominio):
    """Violação de unicidade (UNIQUE / PRIMARY KEY)."""


class ReferenciaInvalida(ErroDominio):
    """Violação de chave estrangeira (FOREIGN KEY)."""


class DadosInvalidos(ErroDominio):
    """Violação de domínio, CHECK ou NOT NULL."""


class RegraViolada(ErroDominio):
    """Violação de regra de negócio validada na camada de serviço."""


class NaoEncontrado(ErroDominio):
    """Recurso inexistente no banco de dados."""

    def __init__(self, recurso: str, chave: object) -> None:
        super().__init__(f"{recurso} não encontrado: {chave}")
        self.recurso = recurso
        self.chave = chave


MENSAGENS: dict[str, str] = {
    # Usuario
    "usuario_email_key": "Já existe um usuário cadastrado com este e-mail.",
    "uq_usuario_email": "Já existe um usuário cadastrado com este e-mail.",
    "usuario_email_check": "Formato de e-mail inválido.",
    "ck_usuario_email": "Formato de e-mail inválido.",
    "usuario_senha_check": "A senha armazenada deve conter o hash criptográfico (mínimo 60 caracteres).",
    "ck_usuario_senha": "A senha armazenada deve conter o hash criptográfico (mínimo 60 caracteres).",
    # Universidade, Area e Palavra_Chave
    "universidade_nome_key": "Já existe uma universidade cadastrada com este nome.",
    "uq_universidade_nome": "Já existe uma universidade cadastrada com este nome.",
    "area_nome_area_key": "Já existe uma área do conhecimento com este nome.",
    "uq_area_nome": "Já existe uma área do conhecimento com este nome.",
    "palavra_chave_palavra_key": "Esta palavra-chave já está cadastrada.",
    "uq_palavra_chave": "Esta palavra-chave já está cadastrada.",
    # Pesquisa
    "pesquisa_ano_publicacao_check": "Ano de publicação fora do intervalo permitido (1900 até o próximo ano).",
    "ck_pesquisa_ano": "Ano de publicação fora do intervalo permitido (1900 até o próximo ano).",
    "pesquisa_id_universidade_fkey": "A universidade informada não existe.",
    "fk_pesquisa_universidade": "A universidade informada não existe.",
    # Analisa
    "analisa_pkey": "Esta pesquisa já possui uma análise registrada.",
    "analisa_id_pesquisa_fkey": "A pesquisa informada para análise não existe.",
    "analisa_id_usuario_fkey": "O administrador informado não existe ou não possui perfil de Admin.",
    # Tabelas associativas (Escreve, Contempla, Relativo_a)
    "escreve_pkey": "Este discente já está vinculado como autor desta pesquisa.",
    "escreve_id_usuario_fkey": "O usuário informado não existe ou não está cadastrado como Discente.",
    "escreve_id_pesquisa_fkey": "A pesquisa informada não existe (ou possui autores vinculados).",
    "contempla_pkey": "Esta área já está associada à pesquisa.",
    "contempla_id_area_fkey": "A área do conhecimento informada não existe.",
    "contempla_id_pesquisa_fkey": "A pesquisa informada não existe (ou possui áreas vinculadas).",
    "relativo_a_pkey": "Esta palavra-chave já está associada à pesquisa.",
    "relativo_a_id_chave_fkey": "A palavra-chave informada não existe.",
    "relativo_a_id_pesquisa_fkey": "A pesquisa informada não existe (ou possui palavras-chave vinculadas).",
}


def traduzir(e: errors.IntegrityError) -> ErroDominio:
    """Converte uma IntegrityError do Psycopg em uma exceção de domínio."""
    nome = e.diag.constraint_name or ""
    msg = MENSAGENS.get(nome, "A operação viola uma restrição de integridade do banco de dados.")

    if isinstance(e, errors.UniqueViolation):
        return Duplicidade(msg)
    if isinstance(e, errors.ForeignKeyViolation):
        return ReferenciaInvalida(msg)
    return DadosInvalidos(msg)