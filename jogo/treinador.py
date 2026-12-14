class Treinador:
    def __init__(self, nome, equipe):
        self.nome = nome
        self.equipe = equipe 
        self.indice_ativo = 0

    def pokemon_ativo(self):
        return self.equipe[self.indice_ativo]

    def pokemon_vivos(self):
        return [p for p in self.equipe if p.esta_vivo()]

    def tem_pokemon_vivos(self):
        return len(self.pokemon_vivos()) > 0

    def trocar_pokemon(self, indice):
        if indice < 0 or indice >= len(self.equipe):
            return False
        if indice == self.indice_ativo:
            return False
        if not self.equipe[indice].esta_vivo():
            return False        

        self.indice_ativo = indice
        return True
    def trocar_automatico(self):
        for i, p in enumerate(self.equipe):
            if p.esta_vivo():
                self.indice_ativo = i
                return True
        return False