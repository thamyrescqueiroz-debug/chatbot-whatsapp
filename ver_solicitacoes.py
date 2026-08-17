ver_solicitacoes.py"""
Script para consultar as solicitações recebidas pelo chatbot.

Como usar:
    python ver_solicitacoes.py            -> mostra as solicitações novas (não vistas ainda)
    python ver_solicitacoes.py --todas     -> mostra TODAS as solicitações já recebidas
    python ver_solicitacoes.py --marcar 3  -> marca a solicitação de id 3 como "atendida"

Rode esse script sempre que for começar a trabalhar (mesmo de madrugada) para ver
o que os clientes pediram durante o dia.
"""

import sqlite3
import sys
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "chatbot.db")


def conectar():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def listar(todas=False):
    conn = conectar()
    if todas:
        linhas = conn.execute(
            "SELECT * FROM solicitacoes ORDER BY criado_em ASC"
        ).fetchall()
    else:
        linhas = conn.execute(
            "SELECT * FROM solicitacoes WHERE status = 'novo' ORDER BY criado_em ASC"
        ).fetchall()
    conn.close()

    if not linhas:
        print("Nenhuma solicitação nova por aqui. ✅" if not todas else "Nenhuma solicitação registrada ainda.")
        return

    rotulo = "no total" if todas else "nova(s)"
    print(f"Você tem {len(linhas)} solicitação(ões) {rotulo}:\n")
    for l in linhas:
        print(f"#{l['id']} - [{l['criado_em']}] {l['nome'] or 'sem nome'} ({l['telefone']})")
        print(f"   Tipo: {l['tipo']}")
        print(f"   Detalhes: {l['detalhe']}")
        print(f"   Status: {l['status']}")
        print()


def marcar_atendida(id_solicitacao):
    conn = conectar()
    conn.execute(
        "UPDATE solicitacoes SET status = 'atendida' WHERE id = ?", (id_solicitacao,)
    )
    conn.commit()
    conn.close()
    print(f"Solicitação #{id_solicitacao} marcada como atendida. ✅")


if __name__ == "__main__":
    args = sys.argv[1:]

    if not os.path.exists(DB_PATH):
        print("Ainda não existe nenhum dado (o arquivo chatbot.db não foi criado).")
        print("Rode o app.py pelo menos uma vez e receba uma mensagem de teste primeiro.")
        sys.exit(0)

    if "--marcar" in args:
        idx = args.index("--marcar")
        try:
            id_solicitacao = int(args[idx + 1])
        except (IndexError, ValueError):
            print("Uso: python ver_solicitacoes.py --marcar <id>")
            sys.exit(1)
        marcar_atendida(id_solicitacao)
    elif "--todas" in args:
        listar(todas=True)
    else:
        listar(todas=False)
