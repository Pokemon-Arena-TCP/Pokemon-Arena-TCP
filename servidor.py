import socket
from jogo.batalha import executar_ataque, quem_ataca_primeiro
from jogo.equipes import carregar_pokedex, montar_equipe_por_indices
from jogo.treinador import Treinador
from rede.protocolo import criar_mensagem, enviar_json, receber_json


def serializar_pokemon(pokemon):
    return {
        "nome": pokemon.nome,
        "tipo": pokemon.tipo,
        "hp_atual": pokemon.hp_atual,
        "hp_maximo": pokemon.hp_maximo,
        "ataque": pokemon.ataque,
        "defesa": pokemon.defesa,
        "velocidade": pokemon.velocidade,
        "vivo": pokemon.esta_vivo(),
        "ataques": pokemon.ataques,
    }


def serializar_equipe(treinador):
    return {
        "nome": treinador.nome,
        "indice_ativo": treinador.indice_ativo,
        "vivos": len(treinador.pokemon_vivos()),
        "equipe": [serializar_pokemon(p) for p in treinador.equipe],
    }


def mostrar_catalogo_local(catalogo):
    print("\n=== POKÉDEX DISPONÍVEL (15 POKÉMON) ===")
    for idx, p in enumerate(catalogo):
        print(
            f"[{idx:2d}] {p['nome']:15s} | Tipo: {p['tipo']:8s} | "
            f"HP: {p['hp']:3d} | ATK: {p['ataque']:3d} | DEF: {p['defesa']:3d} | VEL: {p['velocidade']:3d}"
        )


def escolher_tres_indices_local(total):
    while True:
        entrada = input(f"\nEscolha seus 3 índices distintos (0 a {total - 1}) separados por espaço ou vírgula: ")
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


def mostrar_estado_local(treinador_a, treinador_b, mais_rapido=None):
    ativo_a = treinador_a.pokemon_ativo()
    ativo_b = treinador_b.pokemon_ativo()
    print("\n--- ESTADO DO CAMPO ---")
    print(
        f"{treinador_a.nome} (Servidor) - Vivos: {len(treinador_a.pokemon_vivos())}/3 | "
        f"Ativo: {ativo_a.nome} (HP {ativo_a.hp_atual}/{ativo_a.hp_maximo}, VEL {ativo_a.velocidade})"
    )
    print(
        f"{treinador_b.nome} (Cliente)  - Vivos: {len(treinador_b.pokemon_vivos())}/3 | "
        f"Ativo: {ativo_b.nome} (HP {ativo_b.hp_atual}/{ativo_b.hp_maximo}, VEL {ativo_b.velocidade})"
    )
    if mais_rapido:
        print(f"Iniciativa por velocidade: {mais_rapido} tem prioridade para agir primeiro.")


def mostrar_eventos_local(eventos):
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


def escolher_troca_local(treinador):
    while True:
        print(f"\n{treinador.nome}, escolha um Pokémon vivo para entrar:")
        for idx, p in enumerate(treinador.equipe):
            status = "ATIVO" if idx == treinador.indice_ativo else ("VIVO" if p.esta_vivo() else "DERROTADO")
            print(f"  [{idx}] {p.nome} (HP {p.hp_atual}/{p.hp_maximo}) - {status}")
        escolha = input("Índice do Pokémon: ").strip()
        if not escolha.isdigit():
            print("Digite um número válido.")
            continue
        idx = int(escolha)
        if treinador.trocar_pokemon(idx):
            return idx
        print("Escolha outro Pokémon válido e VIVO.")


def pedir_acao_local(treinador):
    ativo = treinador.pokemon_ativo()
    while True:
        print(f"\nSua vez, {treinador.nome} (Servidor):")
        for i, golpe in enumerate(ativo.ataques, start=1):
            print(f"  [{i}] Golpe: {golpe['nome']} (Dano: {golpe['dano']}, Precisão: {golpe['precisao']}%)")
        print("  [5] Trocar Pokémon vivo")

        opcao = input("Escolha sua ação: ").strip()
        if opcao in ("1", "2", "3", "4"):
            return ("atacar", int(opcao) - 1)
        if opcao == "5":
            vivos_outros = [
                i for i, p in enumerate(treinador.equipe)
                if i != treinador.indice_ativo and p.esta_vivo()
            ]
            if not vivos_outros:
                print("Você não tem outro Pokémon vivo para trocar.")
                continue
            idx_troca = escolher_troca_local(treinador)
            return ("trocar", idx_troca)
        print("Opção inválida.")


def pedir_troca_remota(conexao, buffer, servidor_jog, cliente_jog):
    while True:
        enviar_json(
            conexao,
            criar_mensagem(
                "solicitar_troca",
                mensagem="Seu Pokémon ativo foi derrotado! Escolha outro Pokémon vivo.",
                jogador=serializar_equipe(cliente_jog),
                oponente=serializar_equipe(servidor_jog),
            ),
        )
        msg, buffer = receber_json(conexao, buffer)
        if msg.get("tipo") == "trocar":
            indice = msg.get("indice")
            if isinstance(indice, int) and not isinstance(indice, bool) and cliente_jog.trocar_pokemon(indice):
                return buffer
        enviar_json(conexao, criar_mensagem("erro", mensagem="Escolha de troca inválida."))


def rodar_partida(conexao, catalogo, nome_servidor):
    buffer = b""
    mostrar_catalogo_local(catalogo)
    indices_srv = escolher_tres_indices_local(len(catalogo))
    equipe_srv = montar_equipe_por_indices(indices_srv, catalogo)
    servidor_jog = Treinador(nome_servidor, equipe_srv)

    print("\nAguardando o jogador do cliente escolher a equipe...")
    enviar_json(conexao, criar_mensagem("catalogo", pokemon=catalogo))

    while True:
        msg_selecao, buffer = receber_json(conexao, buffer)
        if msg_selecao.get("tipo") != "selecao":
            enviar_json(conexao, criar_mensagem("erro", mensagem="Esperada mensagem 'selecao'."))
            continue

        nome_cliente = str(msg_selecao.get("treinador", "Jogador 2")).strip() or "Jogador 2"
        indices_cli = msg_selecao.get("indices")

        try:
            equipe_cli = montar_equipe_por_indices(indices_cli, catalogo)
            enviar_json(conexao, criar_mensagem("equipe_confirmada", mensagem="Equipe confirmada! A batalha vai começar."))
            break
        except ValueError as exc:
            enviar_json(conexao, criar_mensagem("erro", mensagem=str(exc)))

    cliente_jog = Treinador(nome_cliente, equipe_cli)
    print(f"Batalha iniciada: {servidor_jog.nome} (Servidor) vs {cliente_jog.nome} (Cliente)!")

    turno = 0
    while servidor_jog.tem_pokemon_vivos() and cliente_jog.tem_pokemon_vivos():
        turno += 1
        ativo_srv = servidor_jog.pokemon_ativo()
        ativo_cli = cliente_jog.pokemon_ativo()
        mais_rapido = quem_ataca_primeiro(ativo_srv, ativo_cli)
        quem_comeca = "servidor" if mais_rapido is ativo_srv else "cliente"

        print(f"\n================ TURNO {turno} ================")
        mostrar_estado_local(servidor_jog, cliente_jog, mais_rapido.nome)
        acao_srv, valor_srv = pedir_acao_local(servidor_jog)

        while True:
            enviar_json(
                conexao,
                criar_mensagem(
                    "seu_turno",
                    turno=turno,
                    quem_comeca_velocidade=quem_comeca,
                    pokemon_mais_rapido=mais_rapido.nome,
                    jogador=serializar_equipe(cliente_jog),
                    oponente=serializar_equipe(servidor_jog),
                ),
            )
            acao_msg, buffer = receber_json(conexao, buffer)
            tipo_cli = acao_msg.get("tipo")

            if tipo_cli == "atacar":
                valor_cli = acao_msg.get("indice_golpe")
                if not isinstance(valor_cli, int) or isinstance(valor_cli, bool):
                    enviar_json(conexao, criar_mensagem("erro", mensagem="Índice de golpe inválido."))
                    continue
                if valor_cli < 0 or valor_cli >= len(cliente_jog.pokemon_ativo().ataques):
                    enviar_json(conexao, criar_mensagem("erro", mensagem="Golpe fora do intervalo (1 a 4)."))
                    continue
                break

            if tipo_cli == "trocar":
                valor_cli = acao_msg.get("indice")
                if not isinstance(valor_cli, int) or isinstance(valor_cli, bool):
                    enviar_json(conexao, criar_mensagem("erro", mensagem="Índice de troca inválido."))
                    continue
                if not cliente_jog.trocar_pokemon(valor_cli):
                    enviar_json(conexao, criar_mensagem("erro", mensagem="Não foi possível trocar para esse Pokémon."))
                    continue
                break

            enviar_json(conexao, criar_mensagem("erro", mensagem="Ação desconhecida."))

        eventos = []

        if acao_srv == "trocar":
            eventos.append(
                {
                    "evento": "troca",
                    "quem": "servidor",
                    "novo_pokemon": servidor_jog.pokemon_ativo().nome,
                    "detalhe": f"{servidor_jog.nome} trocou de Pokémon e perdeu o ataque neste turno.",
                }
            )
        if tipo_cli == "trocar":
            eventos.append(
                {
                    "evento": "troca",
                    "quem": "cliente",
                    "novo_pokemon": cliente_jog.pokemon_ativo().nome,
                    "detalhe": f"{cliente_jog.nome} trocou de Pokémon e perdeu o ataque neste turno.",
                }
            )

        ordem = ["servidor", "cliente"] if quem_comeca == "servidor" else ["cliente", "servidor"]
        for lado in ordem:
            if not (servidor_jog.tem_pokemon_vivos() and cliente_jog.tem_pokemon_vivos()):
                break
            if lado == "servidor" and acao_srv == "atacar" and servidor_jog.pokemon_ativo().esta_vivo():
                res = executar_ataque(servidor_jog.pokemon_ativo(), cliente_jog.pokemon_ativo(), valor_srv)
                eventos.append({"evento": "ataque", "quem": "servidor", **res})
            elif lado == "cliente" and tipo_cli == "atacar" and cliente_jog.pokemon_ativo().esta_vivo():
                res = executar_ataque(cliente_jog.pokemon_ativo(), servidor_jog.pokemon_ativo(), valor_cli)
                eventos.append({"evento": "ataque", "quem": "cliente", **res})

        if not servidor_jog.pokemon_ativo().esta_vivo() and servidor_jog.tem_pokemon_vivos():
            derrotado = servidor_jog.pokemon_ativo().nome
            escolher_troca_local(servidor_jog)
            eventos.append(
                {
                    "evento": "nocaute_troca_servidor",
                    "derrotado": derrotado,
                    "novo_pokemon": servidor_jog.pokemon_ativo().nome,
                }
            )

        if not cliente_jog.pokemon_ativo().esta_vivo() and cliente_jog.tem_pokemon_vivos():
            derrotado = cliente_jog.pokemon_ativo().nome
            buffer = pedir_troca_remota(conexao, buffer, servidor_jog, cliente_jog)
            eventos.append(
                {
                    "evento": "nocaute_troca_cliente",
                    "derrotado": derrotado,
                    "novo_pokemon": cliente_jog.pokemon_ativo().nome,
                }
            )

        mostrar_eventos_local(eventos)
        enviar_json(
            conexao,
            criar_mensagem(
                "resumo_turno",
                turno=turno,
                eventos=eventos,
                jogador=serializar_equipe(cliente_jog),
                oponente=serializar_equipe(servidor_jog),
            ),
        )

    venceu_cliente = cliente_jog.tem_pokemon_vivos() and not servidor_jog.tem_pokemon_vivos()
    vencedor_nome = cliente_jog.nome if venceu_cliente else servidor_jog.nome
    tag_cliente = "[VITORIA]" if venceu_cliente else "[DERROTA]"

    print("\n========================================")
    print(f"FIM DA PARTIDA: {'[VITORIA]' if not venceu_cliente else '[DERROTA]'}")
    print(f"Vencedor: {vencedor_nome} | Total de turnos: {turno}")
    print("========================================")

    enviar_json(
        conexao,
        criar_mensagem(
            "fim_partida",
            resultado=tag_cliente,
            vencedor=vencedor_nome,
            turnos=turno,
            jogador=serializar_equipe(cliente_jog),
            oponente=serializar_equipe(servidor_jog),
        ),
    )


def main():
    ip = input("IP do servidor [127.0.0.1]: ").strip() or "127.0.0.1"
    porta_texto = input("Porta [5000]: ").strip() or "5000"
    porta = int(porta_texto)
    nome_servidor = input("Seu nome de Treinador (Servidor): ").strip() or "Jogador 1"

    catalogo = carregar_pokedex()

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as servidor:
        servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        servidor.bind((ip, porta))
        servidor.listen(1)
        print(f"Servidor ouvindo em {ip}:{porta} (aguardando cliente)...")

        conexao, endereco = servidor.accept()
        with conexao:
            print(f"Cliente conectado de {endereco}")
            rodar_partida(conexao, catalogo, nome_servidor)
            print("Partida encerrada.")


if __name__ == "__main__":
    main()