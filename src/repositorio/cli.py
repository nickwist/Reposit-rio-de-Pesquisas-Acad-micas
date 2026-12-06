"""testando o banco"""
from repositorio.repositorios.banco import BancoDados


def executar() -> None:
    with BancoDados() as banco:
        with banco.sessao() as s:
            universidades = s.universidades.listar()
            relatorio = s.relatorios.pesquisas_por_universidade()
            print("Universidades:", universidades)
            print("Relatório:", relatorio)


if __name__ == "__main__":
    executar()