import json
from jogo.pokemon import Pokemon

with open("dados/pokedex.json", "r", encoding="utf-8") as arquivo:
    pokedex = json.load(arquivo)

dados_mew = pokedex["pokemon"][0]

mew = Pokemon(dados_mew)

print("Nome:", mew.nome)
print("Hp atual:", mew.hp_atual)
print("Hp maximo", mew.hp_maximo)
print("Ataques:", mew.ataques)

mew.receber_dano(35)
print("Hp apos receber dano:", mew.hp_atual)

mew.receber_dano(100)
print("Hp apos dano fatal:", mew.hp_atual)

print("Golpe:", mew.ataques[0]["nome"])
print("Dano:", mew.ataques[0]["dano"])
print("Precisao:", mew.ataques[0]["precisao"])