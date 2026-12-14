import json


class ProtocoloErro(Exception):
    """Erro de serialização, decodificação ou desconexão no protocolo."""


def enviar_json(conexao, mensagem):
    """Serializa um dict/lista em JSON UTF-8 terminado por \\n e envia via TCP."""
    payload = (json.dumps(mensagem, ensure_ascii=False) + "\n").encode("utf-8")
    conexao.sendall(payload)


def receber_json(conexao, buffer):
    """
    Lê da conexão TCP até encontrar '\\n'.
    Retorna (mensagem_dict, buffer_atualizado).
    Levanta ProtocoloErro se a conexão fechar ou o JSON for inválido.
    """
    while b"\n" not in buffer:
        parte = conexao.recv(4096)
        if not parte:
            raise ProtocoloErro("Conexão encerrada pelo peer.")
        buffer += parte

    linha, buffer_restante = buffer.split(b"\n", 1)
    texto = linha.decode("utf-8").strip()
    if not texto:
        raise ProtocoloErro("Mensagem vazia recebida.")

    try:
        dados = json.loads(texto)
    except json.JSONDecodeError as exc:
        raise ProtocoloErro(f"JSON inválido recebido: {exc}") from exc

    return dados, buffer_restante


def criar_mensagem(tipo, **campos):
    """Monta uma mensagem padronizada em JSON."""
    return {"tipo": tipo, **campos}