import argparse

from pathlib import Path
from repositorio.repositorios.banco import BancoDados

def exibir_resultado(resultado):
    if resultado is None:
        print("Nenhum resultado encontrado.")
        return

    if isinstance(resultado, list):
        if not resultado:
            print("Nenhum registro encontrado.")
            return

        for registro in resultado:
            print("-" * 40)
            for campo, valor in registro.items():
                print(f"{campo}: {valor}")
        return

    for campo, valor in resultado.items():
        print(f"{campo}: {valor}")

def criar_parser():
    parser = argparse.ArgumentParser(
        description="Sistema de Repositório de Pesquisas Acadêmicas"
    )

    grupos = parser.add_subparsers(dest="grupo", required=True)

    # Universidade
    universidade = grupos.add_parser("universidade")
    comandos_universidade = universidade.add_subparsers(
        dest="acao", required=True
    )

    comandos_universidade.add_parser("listar")

    buscar = comandos_universidade.add_parser("buscar")
    buscar.add_argument("id", type=int)

    inserir = comandos_universidade.add_parser("inserir")
    inserir.add_argument("nome")
    inserir.add_argument("--endereco")

    atualizar = comandos_universidade.add_parser("atualizar")
    atualizar.add_argument("id", type=int)
    atualizar.add_argument("nome")
    atualizar.add_argument("--endereco")

    remover = comandos_universidade.add_parser("remover")
    remover.add_argument("id", type=int)

    # Palavra-chave
    palavra = grupos.add_parser("palavra-chave")
    comandos_palavra = palavra.add_subparsers(
        dest="acao", required=True
    )

    comandos_palavra.add_parser("listar")

    buscar_palavra = comandos_palavra.add_parser("buscar")
    buscar_palavra.add_argument("id", type=int)

    inserir_palavra = comandos_palavra.add_parser("inserir")
    inserir_palavra.add_argument("palavra")

    atualizar_palavra = comandos_palavra.add_parser("atualizar")
    atualizar_palavra.add_argument("id", type=int)
    atualizar_palavra.add_argument("palavra")

    remover_palavra = comandos_palavra.add_parser("remover")
    remover_palavra.add_argument("id", type=int)

    # Relatórios
    relatorios = grupos.add_parser("relatorio")
    comandos_relatorio = relatorios.add_subparsers(
        dest="acao", required=True
    )

    comandos_relatorio.add_parser("universidades")
    comandos_relatorio.add_parser("categorias")

    # Banco de dados
    banco = grupos.add_parser("banco")
    comandos_banco = banco.add_subparsers(
        dest="acao", required=True
    )

    comandos_banco.add_parser("criar-esquema")
    comandos_banco.add_parser("povoar")

    return parser



def executar(args):

    
    if args.grupo == "banco":

        if args.acao == "criar-esquema":
            caminho = (
                Path(__file__).resolve().parent
                / "sql"
                / "esquema.sql"
            )

            esquema = caminho.read_text(encoding="utf-8")

            with BancoDados() as banco:
                with banco.transacao() as sessao:
                    sessao.conn.execute(esquema)

            print("Esquema criado com sucesso.")
            return

        elif args.acao == "povoar":
            caminho = (
                Path(__file__).resolve().parent
                / "sql"
                / "dados.sql"
            )

            dados = caminho.read_text(encoding="utf-8")

            with BancoDados() as banco:
                with banco.transacao() as sessao:

                    sessao.conn.execute("""
                        CREATE TABLE IF NOT EXISTS
                        public.controle_povoamento (
                            arquivo VARCHAR(100) PRIMARY KEY,
                            executado_em TIMESTAMP
                                NOT NULL DEFAULT CURRENT_TIMESTAMP
                        )
                    """)

                    executado = sessao.conn.execute(
                        """
                        SELECT 1
                        FROM public.controle_povoamento
                        WHERE arquivo = 'dados.sql'
                        """
                    ).fetchone()

                    if executado:
                        print("O povoamento já foi realizado.")
                        return

                    possui_dados = sessao.conn.execute("""
                        SELECT
                            EXISTS (SELECT 1 FROM universidade)
                            OR EXISTS (SELECT 1 FROM area)
                            OR EXISTS (SELECT 1 FROM palavra_chave)
                            OR EXISTS (SELECT 1 FROM usuario)
                    """).fetchone()[0]

                    if possui_dados:
                        raise ValueError(
                            "O banco já possui dados, mas o "
                            "povoamento ainda não foi registrado. "
                            "Execução cancelada para evitar duplicações."
                        )

                    sessao.conn.execute(dados)

                    sessao.conn.execute("""
                        INSERT INTO public.controle_povoamento (arquivo)
                        VALUES ('dados.sql')
                    """)

            print("Povoamento realizado com sucesso.")
            return

    with BancoDados() as banco:
        with banco.sessao() as sessao:

            if args.grupo == "universidade":
                repositorio = sessao.universidades

                if args.acao == "listar":
                    resultado = repositorio.listar()

                elif args.acao == "buscar":
                    resultado = repositorio.buscar_por_id(args.id)

                elif args.acao == "inserir":
                    resultado = repositorio.inserir(
                        args.nome, args.endereco
                    )

                elif args.acao == "atualizar":
                    resultado = repositorio.atualizar(
                        args.id, args.nome, args.endereco
                    )

                elif args.acao == "remover":
                    resultado = repositorio.remover(args.id)

            elif args.grupo == "palavra-chave":
                repositorio = sessao.palavras_chave

                if args.acao == "listar":
                    resultado = repositorio.listar()

                elif args.acao == "buscar":
                    resultado = repositorio.buscar_por_id(args.id)

                elif args.acao == "inserir":
                    resultado = repositorio.inserir(args.palavra)

                elif args.acao == "atualizar":
                    resultado = repositorio.atualizar(
                        args.id, args.palavra
                    )

                elif args.acao == "remover":
                    resultado = repositorio.remover(args.id)

            else:
                repositorio = sessao.relatorios

                if args.acao == "universidades":
                    resultado = repositorio.pesquisas_por_universidade()
                else:
                    resultado = repositorio.pesquisas_por_categoria()

        exibir_resultado(resultado)


def main():
    parser = criar_parser()
    args = parser.parse_args()

    try:
        executar(args)
    except ValueError as erro:
        print(f"Erro: {erro}")


if __name__ == "__main__":
    main()