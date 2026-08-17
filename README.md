# Chatbot de atendimento inicial — WhatsApp

Esse chatbot foi feito para o seu dia a dia: você trabalha sozinha com marketing,
publicidade e fotografia, atende vários clientes, e muitas vezes só vê as mensagens
de madrugada — quando já é "fora do horário comercial" e a mensagem fica esperando
até o dia seguinte.

O que ele faz:

1. Assim que um cliente manda mensagem, ele responde na hora com "bom dia / boa
   tarde / boa noite" (de acordo com o horário) e um menu simples.
2. Pergunta o que o cliente precisa: editar vídeo, métricas mensais, agendar
   reunião, agendar gravação, ou outro assunto.
3. Pede os detalhes do pedido.
4. Guarda tudo organizado, com data e hora, pra você ver quando for trabalhar —
   mesmo que seja 3h da manhã. Assim, se for algo que dá pra fazer na hora (tipo
   uma edição), você já pode adiantar sem esperar o dia seguinte.

Ele **não substitui você** — é só a triagem inicial. Quem responde de verdade,
edita o vídeo, manda as métricas ou confirma a reunião continua sendo você.

## Arquivos do projeto

- `app.py` — o "cérebro" do bot (recebe as mensagens e decide o que responder).
- `ver_solicitacoes.py` — script para você consultar os pedidos recebidos.
- `requirements.txt` — lista de bibliotecas que o projeto precisa.
- `Procfile` — arquivo usado na hospedagem pra saber como iniciar o bot.

## Como funciona por trás dos panos

O WhatsApp não deixa qualquer programa "se conectar" direto nele — é preciso
passar por um serviço autorizado. Vamos usar o **Twilio**, que tem um modo de
teste gratuito chamado *Sandbox*, ideal para começar sem burocracia.

O caminho completo é:

**Cliente manda mensagem no WhatsApp → Twilio recebe → Twilio chama o seu bot
(que precisa estar hospedado num endereço público na internet) → o bot decide a
resposta → Twilio devolve pro cliente no WhatsApp.**

## Como consultar as solicitações recebidas

O script `ver_solicitacoes.py` lê o banco de dados do bot e mostra os pedidos
novos:

```
python ver_solicitacoes.py            # mostra só as solicitações novas
python ver_solicitacoes.py --todas     # mostra todas (novas e já atendidas)
python ver_solicitacoes.py --marcar 3  # marca a solicitação #3 como atendida
```

## Próximos passos possíveis

- **Sair do modo Sandbox:** o modo gratuito exige que cada cliente mande o
  código de ativação uma vez e expira depois de alguns dias sem interação.
  Para um número de WhatsApp Business de verdade, sem essas limitações, o
  caminho é a Meta Cloud API — exige verificação da sua empresa (leva
  alguns dias), mas depois funciona sem esse código de ativação.
- **Personalizar as perguntas do menu:** dá pra editar o texto de `MENU_TEXT`
  e o dicionário `TIPOS` no `app.py` para mudar as opções ou o texto das
  perguntas.
- **Notificação automática:** hoje o bot só guarda os pedidos; se quiser, dá
  pra fazer ele te avisar (por e-mail, por exemplo) quando chegar algo
  urgente.

Qualquer dúvida, me chama que eu ajudo passo a passo.
