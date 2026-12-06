from typing import Any

MSG: dict[str, str] = {
    "missing": "campo obrigatório",
    "greater_than": "deve ser maior que {gt}",
    "greater_than_equal": "deve ser maior ou igual a {ge}",
    "less_than_equal": "deve ser menor ou igual a {le}",
    "string_too_short": "deve ter ao menos {min_length} caractere(s)",
    "string_too_long": "deve ter no máximo {max_length} caracteres",
    "int_parsing": "número inteiro inválido",
    "decimal_parsing": "número decimal inválido",
    "date_parsing": "data inválida (use o formato AAAA-MM-DD)",
    "literal_error": "valores aceitos: {expected}",
    "value_error": "{error}",
}


def mensagens(erros: list[dict[str, Any]]) -> list[str]:
    """Converte a lista de erros do Pydantic em mensagens legíveis em português."""
    saida: list[str] = []
    for err in erros:
        campo = ".".join(str(parte) for parte in err["loc"] if parte != "body")
        modelo = MSG.get(err["type"], err["msg"])
        ctx = {k: str(v) for k, v in err.get("ctx", {}).items()}
        texto = modelo.format(**ctx) if ctx else modelo
        saida.append(f"{campo}: {texto}" if campo else texto)
    return saida