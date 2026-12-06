import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv
from psycopg.conninfo import make_conninfo

@dataclass(frozen=True)
class Config:
    conninfo: str
    pool_max: int = 10
    prepare_threshold: int | None = 5

def carregar() -> Config:
    load_dotenv(Path(__file__).resolve().parents[2] / ".env", override = False)

    obrigatorias = ("PGHOST", "PGDATABASE", "PGUSER")
    faltando = [v for v in obrigatorias if not os.getenv(v)]

    if faltando:
        raise SystemExit(
            "Variáveis de ambiente ausentes: " + ", ".join(faltando)
        )

    conninfo = make_conninfo(
        application_name="repositorio-pesquisas",
        connect_timeout=os.getenv("PGCONNECT_TIMEOUT", "5"),
    )

    limiar = os.getenv("PREPARE_THRESHOLD", "5")

    return Config(
        conninfo=conninfo,
        pool_max=int(os.getenv("POOL_MAX", "10")),
        prepare_threshold=None if limiar.lower() == "off" else int(limiar),
    )