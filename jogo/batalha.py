import random

FATOR_DANO = 0.5

VANTAGENS_TIPO = {
    "FOGO": {"forte": {"PLANTA"}, "fraco": {"AGUA"}},
    "AGUA": {"forte": {"FOGO", "TERRA"}, "fraco": {"PLANTA", "ELETRICO"}},
    "PLANTA": {"forte": {"AGUA", "TERRA"}, "fraco": {"FOGO"}},
    "ELETRICO": {"forte": {"AGUA"}, "fraco": {"TERRA"}},
    "TERRA": {"forte": {"ELETRICO", "FOGO"}, "fraco": {"AGUA", "PLANTA"}},
    "PSIQUICO": {"forte": {"FANTASMA"}, "fraco": set()},
    "FANTASMA": {"forte": {"PSIQUICO", "NORMAL"}, "fraco": {"FANTASMA"}},
    "DRAGAO": {"forte": {"DRAGAO"}, "fraco": set()},
    "NORMAL": {"forte": set(), "fraco": set()},
}


def multiplicador_tipo(tipo_atacante, tipo_defensor):
    regras = VANTAGENS_TIPO.get(tipo_atacante.upper(), {"forte": set(), "fraco": set()})
    defensor = tipo_defensor.upper()
    if defensor in regras["forte"]:
        return 1.5
    if defensor in regras["fraco"]:
        return 0.5
    return 1.0


def quem_ataca_primeiro(pokemon_a, pokemon_b):
    if pokemon_a.velocidade > pokemon_b.velocidade:
        return pokemon_a
    if pokemon_b.velocidade > pokemon_a.velocidade:
        return pokemon_b
    return random.choice([pokemon_a, pokemon_b])


def acertou_golpe(golpe):
    return random.randint(1, 100) <= golpe["precisao"]


def calcular_dano(atacante, defensor, golpe):
    defesa_segura = max(1, defensor.defesa)
    mult_tipo = multiplicador_tipo(atacante.tipo, defensor.tipo)
    dano = golpe["dano"] * (atacante.ataque / defesa_segura) * FATOR_DANO * mult_tipo
    return max(1, round(dano)), mult_tipo


def executar_ataque(atacante, defensor, indice_golpe):
    golpe = atacante.ataques[indice_golpe]
    acertou = acertou_golpe(golpe)
    dano = 0
    mult_tipo = 1.0

    if acertou:
        dano, mult_tipo = calcular_dano(atacante, defensor, golpe)
        defensor.receber_dano(dano)

    return {
        "atacante": atacante.nome,
        "defensor": defensor.nome,
        "golpe": golpe["nome"],
        "acertou": acertou,
        "multiplicador_tipo": mult_tipo,
        "dano": dano,
        "hp_defensor": defensor.hp_atual,
    }