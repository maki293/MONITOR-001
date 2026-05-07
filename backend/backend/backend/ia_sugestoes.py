# ia_sugestoes.py
class IASugestoes:
    def __init__(self):
        pass
    
    def gerar_sugestao(self, esteira_principal, linhas, buffers, cor_robo_atual, tinta_restante):
        """
        Gera sugestões baseadas no estado atual do sistema
        """
        
        sugestoes = {
            "linha_sugerida": None,
            "cor_sugerida": None,
            "mensagem": "",
            "prioridade": "normal",
            "detalhes": {},
            "tipo_acao": "enviar"  # "pintar" ou "enviar"
        }
        
        # Verificar se há carrocerias nas linhas para PINTAR
        for i in range(1, 4):  # Apenas linhas 1, 2, 3
            key = f"linha{i}_carrocerias"
            carrocerias_na_linha = linhas.get(key, [])
            if carrocerias_na_linha:
                primeira = carrocerias_na_linha[0]
                cor_primeira = primeira.get("cor", "desconhecido")
                modelo_primeira = primeira.get("modelo", "desconhecido")
                
                # PRIORIDADE 1: Linha com carroceria para PINTAR (tinta igual)
                if cor_primeira == cor_robo_atual and tinta_restante > 0:
                    sugestoes["linha_sugerida"] = i
                    sugestoes["cor_sugerida"] = cor_primeira
                    sugestoes["prioridade"] = "alta"
                    sugestoes["tipo_acao"] = "pintar"
                    sugestoes["mensagem"] = f"🎨 PINTAR AGORA: Carroceria {modelo_primeira.upper()} {cor_primeira} na Linha {i} pode ser pintada! (tinta igual)"
                    sugestoes["detalhes"] = {
                        "motivo": "pintar_agora",
                        "linha": i,
                        "cor": cor_primeira,
                        "modelo": modelo_primeira,
                        "tinta_restante": tinta_restante
                    }
                    return sugestoes
                else:
                    # Sugere TROCAR TINTA para pintar
                    sugestoes["linha_sugerida"] = i
                    sugestoes["cor_sugerida"] = cor_primeira
                    sugestoes["prioridade"] = "media"
                    sugestoes["tipo_acao"] = "trocar_tinta"
                    sugestoes["mensagem"] = f"🔄 TROCAR TINTA: Para pintar {modelo_primeira.upper()} {cor_primeira} da Linha {i}, troque a tinta do robô para {cor_primeira}."
                    sugestoes["detalhes"] = {
                        "motivo": "trocar_tinta",
                        "linha": i,
                        "cor": cor_primeira,
                        "modelo": modelo_primeira,
                        "tinta_restante": tinta_restante,
                        "cor_robo_atual": cor_robo_atual
                    }
                    return sugestoes
        
        # Se não há carrocerias nas linhas, verificar esteira principal
        if not esteira_principal or len(esteira_principal) == 0:
            sugestoes["mensagem"] = "⏳ Aguardando novas carrocerias na esteira principal."
            sugestoes["prioridade"] = "baixa"
            sugestoes["tipo_acao"] = "aguardar"
            return sugestoes
        
        # Pega a primeira carroceria da esteira (a verde)
        primeira_carroceria = esteira_principal[0]
        cor_primeira = primeira_carroceria.get("cor", "desconhecido")
        modelo_primeira = primeira_carroceria.get("modelo", "desconhecido")
        
        # Contar quantas carrocerias em cada linha
        totais_linhas = {}
        for i in range(1, 4):
            key = f"linha{i}_carrocerias"
            totais_linhas[i] = len(linhas.get(key, []))
        
        # Encontrar a linha com MENOS carrocerias (balanceamento)
        linha_mais_vazia = min(totais_linhas, key=totais_linhas.get)
        
        # Sugerir enviar para linha mais vazia
        sugestoes["linha_sugerida"] = linha_mais_vazia
        sugestoes["cor_sugerida"] = cor_primeira
        sugestoes["prioridade"] = "normal"
        sugestoes["tipo_acao"] = "enviar"
        sugestoes["mensagem"] = f"📦 SUGESTÃO: Envie a carroceria {modelo_primeira.upper()} {cor_primeira} para a Linha {linha_mais_vazia} (mais vazia)."
        sugestoes["detalhes"] = {
            "motivo": "balanceamento",
            "cor_carro": cor_primeira,
            "linha_mais_vazia": linha_mais_vazia,
            "totais_linhas": totais_linhas
        }
        
        return sugestoes
        
        # PRIORIDADE 2: Buffer com lote disponível para pintura (>=5 carrocerias da mesma cor)
        cor_com_lote = None
        for cor, qtd in buffers.items():
            if qtd >= 5:
                cor_com_lote = cor
                break
        
        if cor_com_lote:
            # Verificar qual linha tem mais carrocerias daquela cor
            linha_com_mais_da_cor = None
            maior_qtd = 0
            for i in range(1, 5):
                key = f"linha{i}_carrocerias"
                qtd_na_linha = sum(1 for c in linhas.get(key, []) if c.get("cor") == cor_com_lote)
                if qtd_na_linha > maior_qtd:
                    maior_qtd = qtd_na_linha
                    linha_com_mais_da_cor = i
            
            sugestoes["cor_sugerida"] = cor_com_lote
            sugestoes["prioridade"] = "alta"
            sugestoes["mensagem"] = f"🎨 SUGESTÃO: Há um lote de {cor_com_lote} no buffer! Pinte as carrocerias da Linha {linha_com_mais_da_cor if linha_com_mais_da_cor else 1} para liberar espaço."
            sugestoes["detalhes"] = {
                "motivo": "lote_disponivel",
                "cor": cor_com_lote,
                "quantidade": buffers[cor_com_lote],
                "linha_com_cor": linha_com_mais_da_cor
            }
            return sugestoes
        
        # PRIORIDADE 3: Tinta acabou
        if tinta_restante == 0:
            # Verificar qual cor tem mais carrocerias nos buffers
            cor_com_mais = max(buffers, key=buffers.get) if any(buffers.values()) else None
            
            sugestoes["cor_sugerida"] = cor_com_mais
            sugestoes["prioridade"] = "alta"
            sugestoes["mensagem"] = f"🔄 TINTA ESGOTADA! Reabasteça com tinta {cor_com_mais if cor_com_mais else 'branca'} para continuar pintando."
            sugestoes["detalhes"] = {
                "motivo": "tinta_acabou",
                "tinta_restante": tinta_restante
            }
            return sugestoes
        
        # PRIORIDADE 4: Cor da carroceria verde combina com a cor do robô
        if cor_primeira == cor_robo_atual and tinta_restante > 0:
            # Pode pintar direto, então sugestão é enviar para qualquer linha com espaço
            sugestoes["linha_sugerida"] = linha_mais_vazia
            sugestoes["cor_sugerida"] = None
            sugestoes["prioridade"] = "media"
            sugestoes["mensagem"] = f"✅ SUGESTÃO: A carroceria {modelo_primeira.upper()} {cor_primeira} pode ser PINTADA DIRETO! Envie para Linha {linha_mais_vazia} (mais vazia)."
            sugestoes["detalhes"] = {
                "motivo": "cor_combina",
                "cor_robo": cor_robo_atual,
                "tinta_restante": tinta_restante
            }
            return sugestoes
        
        # PRIORIDADE 5: Sugerir linha mais vazia para enviar a carroceria verde
        # Verificar qual linha tem MENOS carrocerias da mesma cor da carroceria verde
        linha_com_menos_da_mesma_cor = None
        menor_qtd = float('inf')
        for i in range(1, 5):
            key = f"linha{i}_carrocerias"
            qtd_na_linha = sum(1 for c in linhas.get(key, []) if c.get("cor") == cor_primeira)
            if qtd_na_linha < menor_qtd:
                menor_qtd = qtd_na_linha
                linha_com_menos_da_mesma_cor = i
        
        # Se a carroceria verde tem uma cor diferente da tinta do robô
        sugestoes["linha_sugerida"] = linha_com_menos_da_mesma_cor if linha_com_menos_da_mesma_cor else linha_mais_vazia
        sugestoes["cor_sugerida"] = cor_primeira
        sugestoes["prioridade"] = "normal"
        sugestoes["mensagem"] = f"📦 SUGESTÃO: Envie a carroceria {modelo_primeira.upper()} {cor_primeira} para a Linha {sugestoes['linha_sugerida']} (onde há menos carrocerias desta cor)."
        sugestoes["detalhes"] = {
            "motivo": "balanceamento",
            "cor_carro": cor_primeira,
            "linha_mais_vazia": linha_mais_vazia,
            "totais_linhas": totais_linhas
        }
        
        return sugestoes