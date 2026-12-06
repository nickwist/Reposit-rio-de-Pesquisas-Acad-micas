from repositorio.repositorios.palavra_chave import PalavraChaveRepositorio

class PalavraChaveServico:
    def __init__(self, conn):
        self.conn = conn
        self.repositorio = PalavraChaveRepositorio(conn)

    def listar(self):
        return self.repositorio.listar()

    def buscar_por_id(self, id_chave: int):
        palavra_chave = self.repositorio.buscar_por_id(id_chave)

        if palavra_chave is None:
            raise ValueError("Palavra-chave não encontrada.")

        return palavra_chave

    def inserir(self, palavra: str):
        palavra = palavra.strip()

        if not palavra:
            raise ValueError("A palavra-chave é obrigatória.")

        with self.conn.transaction():
            return self.repositorio.inserir(palavra)

    def atualizar(self, id_chave: int, palavra: str):
        palavra = palavra.strip()

        if not palavra:
            raise ValueError("A palavra-chave é obrigatória.")

        with self.conn.transaction():
            palavra_chave = self.repositorio.atualizar(id_chave, palavra)

            if palavra_chave is None:
                raise ValueError("Palavra-chave não encontrada.")

            return palavra_chave

    def remover(self, id_chave: int):
        with self.conn.transaction():
            palavra_chave = self.repositorio.remover(id_chave)

            if palavra_chave is None:
                raise ValueError("Palavra-chave não encontrada.")

            return palavra_chave
