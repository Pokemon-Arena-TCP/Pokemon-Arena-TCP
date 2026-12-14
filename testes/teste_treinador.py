import json
from jogo.pokemon import Pokemon
from jogo.treinador import Treinador

with open("dados/pokedex.json", "r", encoding="utf-8") as arquivo:
    pokedex = json.load(arquivo)

equipe = [Pokemon(pokedex["pokemon"][i]) for i in (0, 1, 2)]
ash = Treinador("Ash", equipe)

print("Ativo:", ash.pokemon_ativo().nome)
print("Vivos:", len(ash.pokemon_vivos()))

print("Trocar para 1:", ash.trocar_pokemon(1))
print("Ativo:", ash.pokemon_ativo().nome)
print("Trocar para 1 de novo:", ash.trocar_pokemon(1))
print("Trocar para 9:", ash.trocar_pokemon(9))

ash.pokemon_ativo().receber_dano(9999)
print("Arceus vivo?", ash.pokemon_ativo().esta_vivo())

resultado = ash.trocar_automatico()
print("Trocou automatico:", resultado)
print("Indice ativo:", ash.indice_ativo)
print("Ativo agora:", ash.pokemon_ativo().nome)

for p in ash.equipe:
    p.receber_dano(9999)
print("Ainda tem vivo?", ash.tem_pokemon_vivos())