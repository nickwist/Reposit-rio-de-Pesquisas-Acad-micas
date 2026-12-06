
from repositorio.repositorios.universidade import UniversidadeRepositorio


class UniversidadeServico:
    def __init__(self, conn):
        self.conn = conn
        self.repositorio = UniversidadeRepositorio(conn)

    def listar(self):
        return self.repositorio.listar()

    def buscar_por_id(self, id_universidade: int):
        universidade = self.repositorio.buscar_por_id(id_universidade)

        if universidade is None:
            raise ValueError("Universidade não encontrada.")

        return universidade

    def inserir(self, nome: str, endereco: str | None = None):
        nome = nome.strip()

        if not nome:
            raise ValueError("O nome da universidade é obrigatório.")

        with self.conn.transaction():
            return self.repositorio.inserir(nome, endereco)

    def atualizar(self, id_universidade: int, nome: str, endereco: str | None = None):
        nome = nome.strip()

        if not nome:
            raise ValueError("O nome da universidade é obrigatório.")

        with self.conn.transaction():
            universidade = self.repositorio.atualizar(
                id_universidade, nome, endereco
            )

            if universidade is None:
                raise ValueError("Universidade não encontrada.")

            return universidade

    def remover(self, id_universidade: int):
        with self.conn.transaction():
            universidade = self.repositorio.remover(id_universidade)

            if universidade is None:
                raise ValueError("Universidade não encontrada.")

            return universidade
