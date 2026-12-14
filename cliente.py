import socket
from rede.protocolo import criar_mensagem, enviar_json, receber_json


def mostrar_catalogo(catalogo):
    print("\n=== POKÉDEX DISPONÍVEL (15 POKÉMON) ===")
    for idx, p in enumerate(catalogo):
        print(
            f"[{idx:2d}] {p['nome']:15s} | Tipo: {p['tipo']:8s} | "
            f"HP: {p['hp']:3d} | ATK: {p['ataque']:3d} | DEF: {p['defesa']:3d} | VEL: {p['velocidade']:3d}"
        )


def escolher_tres_indices(total):
    while True:
        entrada = input(f"\nEscolha 3 índices distintos (0 a {total - 1}) separados por espaço ou vírgula: ")
        partes = entrada.replace(",", " ").split()
        if len(partes) != 3:
            print("Digite exatamente 3 números.")
            continue
        try:
            indices = [int(x) for x in partes]
        except ValueError:
            print("Use apenas números inteiros.")
            continue
        if len(set(indices)) != 3:
            print("Não repita Pokémon na equipe.")
            continue
        if any(i < 0 or i >= total for i in indices):
            print(f"Os índices devem estar entre 0 e {total - 1}.")
            continue
        return indices


def mostrar_estado(jogador, oponente, mais_rapido=None):
    ativo_j = jogador["equipe"][jogador["indice_ativo"]]
    ativo_o = oponente["equipe"][oponente["indice_ativo"]]
    print("\n--- ESTADO DO CAMPO ---")
    print(
        f"Você ({jogador['nome']}) - Vivos: {jogador['vivos']}/3 | "
        f"Ativo: {ativo_j['nome']} (HP {ativo_j['hp_atual']}/{ativo_j['hp_maximo']}, VEL {ativo_j['velocidade']})"
    )
    print(
        f"Oponente ({oponente['nome']}) - Vivos: {oponente['vivos']}/3 | "
        f"Ativo: {ativo_o['nome']} (HP {ativo_o['hp_atual']}/{ativo_o['hp_maximo']}, VEL {ativo_o['velocidade']})"
    )
    if mais_rapido:
        print(f"Iniciativa por velocidade: {mais_rapido} tem prioridade para agir primeiro.")


def mostrar_eventos(eventos):
    print("\n--- RESUMO DA RODADA ---")
    for ev in eventos:
        tipo = ev.get("evento")
        if tipo == "ataque":
            mult = ev.get("multiplicador_tipo", 1.0)
            extra_tipo = f" (vantagem {mult}x)" if mult != 1.0 else ""
            if ev.get("acertou"):
                print(
                    f"[{ev['quem'].upper()}] {ev['atacante']} usou {ev['golpe']} em {ev['defensor']}: "
                    f"{ev['dano']} de dano{extra_tipo}! (HP restante: {ev['hp_defensor']})"
                )
            else:
                print(f"[{ev['quem'].upper()}] {ev['atacante']} tentou {ev['golpe']}, mas errou!")
        elif tipo == "troca":
            print(f"[TROCA] {ev['detalhe']} Novo ativo: {ev['novo_pokemon']}.")
        elif tipo in ("nocaute_troca_servidor", "nocaute_troca_cliente"):
            print(f"[NOCAUTE] {ev['derrotado']} foi derrotado! Entrou em campo: {ev['novo_pokemon']}.")


def escolher_troca_menu(jogador):
    while True:
        print("\nEscolha um Pokémon vivo para entrar:")
        for idx, p in enumerate(jogador["equipe"]):
            status = "ATIVO" if idx == jogador["indice_ativo"] else ("VIVO" if p["vivo"] else "DERROTADO")
            print(f"  [{idx}] {p['nome']} (HP {p['hp_atual']}/{p['hp_maximo']}) - {status}")
        escolha = input("Índice do Pokémon: ").strip()
        if not escolha.isdigit():
            print("Digite um número válido.")
            continue
        idx = int(escolha)
        if idx < 0 or idx >= len(jogador["equipe"]):
            print("Índice fora da equipe.")
            continue
        if idx == jogador["indice_ativo"] or not jogador["equipe"][idx]["vivo"]:
            print("Escolha outro Pokémon que esteja VIVO.")
            continue
        return idx


def main():
    ip = input("IP do servidor [127.0.0.1]: ").strip() or "127.0.0.1"
    porta_texto = input("Porta [5000]: ").strip() or "5000"
    porta = int(porta_texto)
    nome_treinador = input("Nome do Treinador: ").strip() or "Jogador 2"

    buffer = b""

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.connect((ip, porta))
        print(f"Conectado a {ip}:{porta}!")

        msg, buffer = receber_json(sock, buffer)
        if msg.get("tipo") != "catalogo":
            print("Erro ao receber catálogo:", msg)
            return

        catalogo = msg["pokemon"]
        mostrar_catalogo(catalogo)

        while True:
            indices = escolher_tres_indices(len(catalogo))
            enviar_json(sock, criar_mensagem("selecao", treinador=nome_treinador, indices=indices))
            resposta, buffer = receber_json(sock, buffer)
            if resposta.get("tipo") == "erro":
                print("Erro:", resposta.get("mensagem"))
                continue
            print(resposta.get("mensagem", "Equipe confirmada!"))
            resposta, buffer = receber_json(sock, buffer)
            break

        while True:
            if resposta.get("tipo") == "erro":
                print("Aviso do servidor:", resposta.get("mensagem"))
                resposta, buffer = receber_json(sock, buffer)
                continue

            if resposta.get("tipo") == "fim_partida":
                print("\n========================================")
                print(f"FIM DA PARTIDA: {resposta['resultado']}")
                print(f"Vencedor: {resposta['vencedor']} | Total de turnos: {resposta['turnos']}")
                print("========================================")
                break

            if resposta.get("tipo") == "resumo_turno":
                mostrar_eventos(resposta.get("eventos", []))
                resposta, buffer = receber_json(sock, buffer)
                continue

            if resposta.get("tipo") == "solicitar_troca":
                print("\n" + resposta.get("mensagem", "Escolha outro Pokémon."))
                idx_troca = escolher_troca_menu(resposta["jogador"])
                enviar_json(sock, criar_mensagem("trocar", indice=idx_troca))
                resposta, buffer = receber_json(sock, buffer)
                continue

            if resposta.get("tipo") == "seu_turno":
                jogador = resposta["jogador"]
                oponente = resposta["oponente"]
                ativo_j = jogador["equipe"][jogador["indice_ativo"]]

                print(f"\n================ TURNO {resposta['turno']} ================")
                mostrar_estado(jogador, oponente, resposta.get("pokemon_mais_rapido"))

                print("\nAções:")
                for i, golpe in enumerate(ativo_j["ataques"], start=1):
                    print(f"  [{i}] Golpe: {golpe['nome']} (Dano: {golpe['dano']}, Precisão: {golpe['precisao']}%)")
                print("  [5] Trocar Pokémon vivo")

                opcao = input("Escolha sua ação: ").strip()
                if opcao in ("1", "2", "3", "4"):
                    enviar_json(sock, criar_mensagem("atacar", indice_golpe=int(opcao) - 1))
                elif opcao == "5":
                    idx_troca = escolher_troca_menu(jogador)
                    enviar_json(sock, criar_mensagem("trocar", indice=idx_troca))
                else:
                    print("Opção inválida.")
                    continue

                resposta, buffer = receber_json(sock, buffer)
                continue

            resposta, buffer = receber_json(sock, buffer)


if __name__ == "__main__":
    main()