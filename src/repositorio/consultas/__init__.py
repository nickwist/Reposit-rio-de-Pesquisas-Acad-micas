from functools import lru_cache
from pathlib import Path

PASTA = Path(__file__).resolve().parent


@lru_cache(maxsize=None)
def sql_de(nome: str) -> str:
    return (PASTA / f"{nome}.sql").read_text(encoding="utf-8")
