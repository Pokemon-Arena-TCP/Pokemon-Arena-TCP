import json

with open("dados/pokedex.json", "r", encoding="utf-8") as arquivo:
    pokedex = json.load(arquivo)


def buscar_pokemon(nome):
    for pokemon in pokedex["pokemon"]:
        if pokemon["nome"].lower() == nome.lower():
            return pokemon

    return None


resultado = buscar_pokemon("Mew")

if resultado is not None:
    print("Pokémon encontrado")
    print("Nome:", resultado["nome"])
    print("HP:", resultado["hp"])
    print("Ataque:", resultado["ataque"])
    print("Ataques:", resultado["ataques"])
else:
    print("Pokémon não encontrado.")