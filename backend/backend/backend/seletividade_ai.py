class SeletividadeAI:
    def __init__(self, capacidade_tinta=5, limite_esvaziamento=4, lote_minimo=5):
        self.capacidade_tinta = capacidade_tinta
        self.limite_esvaziamento = limite_esvaziamento
        self.lote_minimo = lote_minimo

    def decidir(self, cor_carro, cor_robo, tinta_restante, buffers):

        if cor_carro == cor_robo:
            if tinta_restante > 0:
                return {
                    "acao": "PINTAR_DIRETO",
                    "mensagem": f"Pintando carroceria {cor_carro} diretamente (cor igual)."
                }
            else:
                return {
                    "acao": "REABASTECER_E_PINTAR",
                    "nova_cor": cor_robo,
                    "mensagem": f"Tinta acabou. Reabastecendo e pintando {cor_carro}."
                }

        for cor, qtd in buffers.items():
            if qtd >= self.limite_esvaziamento:
                return {
                    "acao": "ESVAZIAR",
                    "cor_alvo": cor,
                    "mensagem": f"Buffer de {cor} atingiu {qtd} (limite {self.limite_esvaziamento}). Esvaziando totalmente."
                }

        if buffers.get(cor_robo, 0) >= self.lote_minimo:
            if tinta_restante == 0:
                return {
                    "acao": "REABASTECER_PARA_LOTE",
                    "cor_alvo": cor_robo,
                    "mensagem": f"Tinta acabou. Reabastecendo para pintar lote de {cor_robo}."
                }
            else:
                return {
                    "acao": "PINTAR_LOTE",
                    "cor_alvo": cor_robo,
                    "quantidade": min(self.lote_minimo, buffers[cor_robo]),
                    "mensagem": f"Pintando lote de {self.lote_minimo} carrocerias da cor {cor_robo}."
                }

        melhor_cor = None
        maior_qtd = 0
        for cor, qtd in buffers.items():
            if cor != cor_robo and qtd >= self.lote_minimo and qtd > maior_qtd:
                maior_qtd = qtd
                melhor_cor = cor
        if melhor_cor:
            return {
                "acao": "TROCAR_TINTA_PARA_LOTE",
                "nova_cor": melhor_cor,
                "mensagem": f"Trocando tinta para {melhor_cor} (possui {maior_qtd} carrocerias, formando lote)."
            }

        return {
            "acao": "ARMAZENAR",
            "esteira": f"esteira_{cor_carro}",
            "mensagem": f"Carro {cor_carro} armazenado (ainda sem lote completo)."
        }