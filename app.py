"""
Chatbot de atendimento inicial para WhatsApp (marketing / publicidade / fotografia)
------------------------------------------------------------------------------
O que ele faz:
  1. Cumprimenta o cliente de acordo com o horário (bom dia / boa tarde / boa noite).
  2. Mostra um menu com os tipos de solicitação mais comuns.
  3. Pergunta os detalhes da solicitação escolhida.
  4. Salva tudo em um banco de dados local (chatbot.db) para você consultar
     quando for trabalhar, mesmo que seja de madrugada.

Ele NÃO substitui você — só faz a triagem inicial e guarda o pedido do cliente.
"""

import os
import sqlite3
from datetime import datetime
from zoneinfo import ZoneInfo

from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse

app = Flask(__name__)

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "chatbot.db")
TIMEZONE = ZoneInfo("America/Sao_Paulo")

# Nome do negócio (personalize aqui)
NOME_NEGOCIO = os.environ.get("NOME_NEGOCIO", "meu estúdio")

MENU_TEXT = (
    f"👋 Sou o assistente virtual do(a) {NOME_NEGOCIO}. Estou aqui para "
    "anotar sua solicitação e garantir que ela seja atendida assim que possível.\n\n"
    "Escolha uma opção digitando o número:\n"
    "1️⃣ Editar um vídeo\n"
    "2️⃣ Métricas mensais (Instagram/TikTok)\n"
    "3️⃣ Agendar uma reunião\n"
    "4️⃣ Agendar uma gravação/sessão de fotos\n"
    "5️⃣ Outro assunto"
)

# tipo lido no menu -> (nome do tipo, pergunta de detalhe)
TIPOS = {
    "1": (
        "Edição de vídeo",
        "Perfeito! Me conta: qual vídeo é (nome ou link do material) e até quando "
        "você precisa dele pronto?",
    ),
    "2": (
        "Métricas mensais",
        "Show! De qual rede você quer as métricas — Instagram, TikTok ou ambas — "
        "e de qual período?",
    ),
    "3": (
        "Agendar reunião",
        "Vamos marcar! Quais dias e horários funcionam melhor pra você essa semana?",
    ),
    "4": (
        "Agendar gravação/sessão",
        "Legal! Me conta o tipo de gravação (ensaio, evento, produto...), a data "
        "desejada e o local.",
    ),
    "5": (
        "Outro assunto",
        "Sem problemas! Me conta com detalhes o que você precisa que eu te retorno "
        "assim que possível.",
    ),
}

GATILHOS_MENU = {"menu", "oi", "olá", "ola", "início", "inicio", "start", "oii", "opa"}


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS conversas (
            telefone TEXT PRIMARY KEY,
            estado TEXT NOT NULL DEFAULT 'menu',
            tipo_pendente TEXT,
            atualizado_em TEXT
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS solicitacoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            criado_em TEXT NOT NULL,
            telefone TEXT NOT NULL,
            nome TEXT,
            tipo TEXT NOT NULL,
            detalhe TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'novo'
        )
        """
    )
    conn.commit()
    conn.close()


def saudacao():
    hora = datetime.now(TIMEZONE).hour
    if 5 <= hora < 12:
        return "Bom dia"
    if 12 <= hora < 18:
        return "Boa tarde"
    return "Boa noite"


def get_conversa(telefone):
    conn = get_db()
    row = conn.execute(
        "SELECT * FROM conversas WHERE telefone = ?", (telefone,)
    ).fetchone()
    conn.close()
    return row


def set_conversa(telefone, estado, tipo_pendente=None):
    conn = get_db()
    conn.execute(
        """
        INSERT INTO conversas (telefone, estado, tipo_pendente, atualizado_em)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(telefone) DO UPDATE SET
            estado = excluded.estado,
            tipo_pendente = excluded.tipo_pendente,
            atualizado_em = excluded.atualizado_em
        """,
        (telefone, estado, tipo_pendente, datetime.now(TIMEZONE).isoformat()),
    )
    conn.commit()
    conn.close()


def salvar_solicitacao(telefone, nome, tipo, detalhe):
    conn = get_db()
    conn.execute(
        """
        INSERT INTO solicitacoes (criado_em, telefone, nome, tipo, detalhe, status)
        VALUES (?, ?, ?, ?, ?, 'novo')
        """,
        (datetime.now(TIMEZONE).isoformat(), telefone, nome, tipo, detalhe),
    )
    conn.commit()
    conn.close()


def menu_completo():
    return f"{saudacao()}! {MENU_TEXT}"


@app.route("/whatsapp", methods=["POST"])
def whatsapp_webhook():
    mensagem = (request.values.get("Body") or "").strip()
    telefone = request.values.get("From", "")
    nome = request.values.get("ProfileName", "")

    resposta = MessagingResponse()
    msg = resposta.message()

    texto_lower = mensagem.lower()
    conversa = get_conversa(telefone)

    # Reinicia a conversa se o cliente pedir o menu ou for a primeira mensagem
    if conversa is None or texto_lower in GATILHOS_MENU:
        set_conversa(telefone, "menu")
        msg.body(menu_completo())
        return str(resposta)

    estado = conversa["estado"]

    if estado == "menu":
        if mensagem.strip() in TIPOS:
            tipo, pergunta = TIPOS[mensagem.strip()]
            set_conversa(telefone, "aguardando_detalhe", tipo)
            msg.body(pergunta)
        else:
            msg.body("Não entendi 🙏 Escolha um número de 1 a 5:\n\n" + MENU_TEXT)
        return str(resposta)

    if estado == "aguardando_detalhe":
        tipo = conversa["tipo_pendente"]
        salvar_solicitacao(telefone, nome, tipo, mensagem)
        set_conversa(telefone, "concluido")
        msg.body(
            "Recebi sua solicitação! 📋\n"
            f"Tipo: {tipo}\n"
            f"Detalhes: {mensagem}\n\n"
            "Vou te responder assim que possível. Obrigada por avisar! 💛\n\n"
            "(Digite *menu* a qualquer momento para fazer um novo pedido.)"
        )
        return str(resposta)

    # Estado "concluido" ou desconhecido -> volta pro menu
    set_conversa(telefone, "menu")
    msg.body(menu_completo())
    return str(resposta)


@app.route("/", methods=["GET"])
def health_check():
    return "Chatbot no ar! ✅"


# Garante que o banco existe tanto rodando com "python app.py" quanto com gunicorn
init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
