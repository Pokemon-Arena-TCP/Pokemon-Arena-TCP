import json
from jogo.pokemon import Pokemon
from jogo.batalha import quem_ataca_primeiro, executar_ataque, acertou_golpe

with open("dados/pokedex.json", "r", encoding="utf-8") as arquivo:
    pokedex = json.load(arquivo)

mew = Pokemon(pokedex["pokemon"][0])
mewtwo = Pokemon(pokedex["pokemon"][12])

primeiro = quem_ataca_primeiro(mew, mewtwo)
print("Ataca primeiro", primeiro.nome)

for _ in range(5):
    resultado = executar_ataque(mew, mewtwo, 0)
    print(resultado)

golpe_teste = {"nome": "Teste", "dano": 50, "precisao": 50}
acertos = sum(1 for _ in range(1000) if acertou_golpe(golpe_teste))
print("Acertos em 1000 tentativas (esperando -500):", acertos)