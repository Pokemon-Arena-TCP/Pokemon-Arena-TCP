class Pokemon:
    def __init__(self, dados):
        self.nome = dados["nome"]
        self.tipo = dados["tipo"]
        self.hp_maximo = dados["hp"]
        self.hp_atual = dados["hp"]
        self.ataque = dados["ataque"]
        self.defesa = dados["defesa"]
        self.velocidade = dados["velocidade"]
        self.ataques = dados["ataques"]

    def receber_dano(self, dano):
        self.hp_atual -= dano
        if self.hp_atual < 0:
            self.hp_atual =0

    def esta_vivo(self):
        return self.hp_atual > 0 

    