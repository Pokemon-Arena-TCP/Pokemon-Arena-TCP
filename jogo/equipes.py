import json
import random
from pathlib import Path
from jogo.pokemon import Pokemon

CAMINHO_POKEDEX_PADRAO = Path(__file__).resolve().parent.parent / "dados" / "pokedex.json"


def carregar_pokedex(caminho=CAMINHO_POKEDEX_PADRAO):
    with open(caminho, "r", encoding="utf-8") as arquivo:
        dados = json.load(arquivo)
    return dados["pokemon"]


def validar_indices_equipe(indices, total_disponiveis, tamanho=3):
    if not isinstance(indices, list) or len(indices) != tamanho:
        return False, f"A equipe deve conter exatamente {tamanho} Pokémon."

    if any(isinstance(i, bool) or not isinstance(i, int) for i in indices):
        return False, "Os índices da equipe devem ser números inteiros."

    if len(set(indices)) != len(indices):
        return False, "Não é permitido repetir Pokémon na mesma equipe."

    if any(i < 0 or i >= total_disponiveis for i in indices):
        return False, f"Escolha índices entre 0 e {total_disponiveis - 1}."

    return True, None


def montar_equipe_por_indices(indices, catalogo=None):
    if catalogo is None:
        catalogo = carregar_pokedex()

    valido, erro = validar_indices_equipe(indices, len(catalogo), tamanho=3)
    if not valido:
        raise ValueError(erro)

    return [Pokemon(catalogo[i]) for i in indices]


def sortear_equipe_cpu(catalogo=None, indices_excluidos=None, tamanho=3):
    if catalogo is None:
        catalogo = carregar_pokedex()

    excluidos = set(indices_excluidos or [])
    disponiveis = [i for i in range(len(catalogo)) if i not in excluidos]

    if len(disponiveis) < tamanho:
        raise ValueError("Não há Pokémon suficientes disponíveis para sortear a equipe da CPU.")

    escolhidos = random.sample(disponiveis, tamanho)
    return [Pokemon(catalogo[i]) for i in escolhidos], escolhidos