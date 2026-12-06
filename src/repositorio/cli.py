import argparse

from repositorio.db import criar_pool
from repositorio.servico.universidade import UniversidadeServico
from repositorio.servico.palavra_chave import PalavraChaveServico
from repositorio.servico.relatorios import RelatoriosServico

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

    # universidade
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

    # palavra-chave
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

    # relatório
    relatorios = grupos.add_parser("relatorio")
    comandos_relatorio = relatorios.add_subparsers(
        dest="acao", required=True
    )

    comandos_relatorio.add_parser("universidades")
    comandos_relatorio.add_parser("categorias")

    return parser


def executar(args):
    pool = criar_pool()

    try:
        with pool.connection() as conn:

            if args.grupo == "universidade":
                servico = UniversidadeServico(conn)

                if args.acao == "listar":
                    resultado = servico.listar()

                elif args.acao == "buscar":
                    resultado = servico.buscar_por_id(args.id)

                elif args.acao == "inserir":
                    resultado = servico.inserir(
                        args.nome, args.endereco
                    )

                elif args.acao == "atualizar":
                    resultado = servico.atualizar(
                        args.id, args.nome, args.endereco
                    )

                elif args.acao == "remover":
                    resultado = servico.remover(args.id)

            elif args.grupo == "palavra-chave":
                servico = PalavraChaveServico(conn)

                if args.acao == "listar":
                    resultado = servico.listar()

                elif args.acao == "buscar":
                    resultado = servico.buscar_por_id(args.id)

                elif args.acao == "inserir":
                    resultado = servico.inserir(args.palavra)

                elif args.acao == "atualizar":
                    resultado = servico.atualizar(
                        args.id, args.palavra
                    )

                elif args.acao == "remover":
                    resultado = servico.remover(args.id)

            else:
                servico = RelatoriosServico(conn)

                if args.acao == "universidades":
                    resultado = servico.pesquisas_por_universidade()

                else:
                    resultado = servico.pesquisas_por_categoria()

            exibir_resultado(resultado)

    except ValueError as erro:
        print(f"Erro: {erro}")

    finally:
        pool.close()


def main():
    parser = criar_parser()
    args = parser.parse_args()
    executar(args)


if __name__ == "__main__":
    main()
