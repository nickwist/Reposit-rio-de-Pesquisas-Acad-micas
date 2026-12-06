from repositorio.repositorios.relatorios import RelatoriosRepositorio

class RelatoriosServico:
    def __init__(self, conn):
        self.repositorio = RelatoriosRepositorio(conn)

    def pesquisas_por_universidade(self):
        return self.repositorio.pesquisas_por_universidade()

    def pesquisas_por_categoria(self):
        return self.repositorio.pesquisas_por_categoria()
