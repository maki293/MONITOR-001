# pip install flask
# pip install flask_cors

import json
from flask import Flask, request, jsonify
from flask_cors import CORS
from seletividade_ai import SeletividadeAI
from ia_sugestoes import IASugestoes
from datetime import datetime

app = Flask(__name__)
CORS(app)

ai = SeletividadeAI(capacidade_tinta=5, limite_esvaziamento=4, lote_minimo=5)
ia_sugestoes = IASugestoes()

buffers = {
    "branco": 0,
    "cinza": 0,
    "preto": 0,
    "vermelho": 0
}

cor_robo_atual = "branco"
tinta_restante = 5

# Armazenar carrocerias com modelo
carrocerias_armazenadas = []  # Lista de dicionários com {cor, modelo, timestamp}

def addLog(mensagem):
    """Adiciona mensagem ao log do console"""
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {mensagem}")

def pintar_quantidade(cor_alvo, quantidade):
    global buffers, tinta_restante, carrocerias_armazenadas
    if quantidade <= 0:
        return 0
    
    addLog(f"Iniciando pintura de {quantidade} carrocerias na cor {cor_alvo}")
    
    if tinta_restante < quantidade:
        reabastecimentos = (quantidade - tinta_restante + ai.capacidade_tinta - 1) // ai.capacidade_tinta
        addLog(f"Tinta insuficiente! Reabastecendo {reabastecimentos}x")
        tinta_restante += reabastecimentos * ai.capacidade_tinta
    
    buffers[cor_alvo] -= quantidade
    tinta_restante -= quantidade
    
    # Remover carrocerias pintadas do armazenamento
    pintadas = 0
    nova_lista = []
    for item in carrocerias_armazenadas:
        if item['cor'] == cor_alvo and pintadas < quantidade:
            pintadas += 1
            continue
        nova_lista.append(item)
    carrocerias_armazenadas = nova_lista
    
    addLog(f"✅ Pintura concluída! Tinta restante: {tinta_restante}")
    return quantidade

def esvaziar_buffer(cor_alvo):
    global buffers, tinta_restante, cor_robo_atual, carrocerias_armazenadas
    total = buffers[cor_alvo]
    if total == 0:
        return 0
    
    addLog(f"Esvaziando buffer da cor {cor_alvo} - {total} carrocerias")
    cor_robo_atual = cor_alvo
    
    if tinta_restante < total:
        reabastecimentos = (total - tinta_restante + ai.capacidade_tinta - 1) // ai.capacidade_tinta
        addLog(f"Reabastecendo {reabastecimentos}x para pintar tudo")
        tinta_restante += reabastecimentos * ai.capacidade_tinta
    
    buffers[cor_alvo] = 0
    tinta_restante -= total
    
    # Remover carrocerias esvaziadas
    nova_lista = []
    for item in carrocerias_armazenadas:
        if item['cor'] != cor_alvo:
            nova_lista.append(item)
    carrocerias_armazenadas = nova_lista
    
    addLog(f"Buffer esvaziado! Tinta restante: {tinta_restante}")
    return total

@app.route("/api/decidir", methods=["POST"])
def decidir():
    global cor_robo_atual, buffers, tinta_restante, carrocerias_armazenadas
    data = request.get_json()
    cor_carro = data.get("cor_carro")
    modelo_carro = data.get("modelo_carro", "desconhecido")
    
    if not cor_carro:
        return jsonify({"erro": "Cor não informada"}), 400

    addLog(f"Recebendo carroceria: {modelo_carro} - Cor: {cor_carro}")
    
    # SEMPRE ARMAZENAR PRIMEIRO (não pintar direto)
    buffers[cor_carro] = buffers.get(cor_carro, 0) + 1
    carrocerias_armazenadas.append({
        'cor': cor_carro,
        'modelo': modelo_carro,
        'timestamp': datetime.now().isoformat()
    })
    addLog(f"ARMAZENADO: {modelo_carro} {cor_carro} | Buffer {cor_carro}: {buffers[cor_carro]}")
    
    decisao_acao = {
        "acao": "ARMAZENAR",
        "mensagem": f"Carroceria {modelo_carro} {cor_carro} armazenada no buffer."
    }
    
    # Verificar se precisa esvaziar algum buffer (regra da IA)
    for cor, qtd in buffers.items():
        if qtd >= ai.limite_esvaziamento:
            addLog(f"Buffer da cor {cor} atingiu {qtd} (limite {ai.limite_esvaziamento})")
            # Não esvazia automaticamente, só avisa
    
    return jsonify({
        "decisao": decisao_acao,
        "cor_robo_atual": cor_robo_atual,
        "tinta_restante": tinta_restante,
        "buffers": buffers
    })

@app.route("/api/pintar", methods=["POST"])
def pintar_cor():
    """Pinta todas as carrocerias de uma cor específica"""
    global cor_robo_atual, buffers, tinta_restante, carrocerias_armazenadas
    
    data = request.get_json()
    cor = data.get("cor")
    
    if not cor:
        return jsonify({"erro": "Cor não informada"}), 400
    
    if buffers.get(cor, 0) == 0:
        return jsonify({"erro": f"Não há carrocerias da cor {cor} para pintar"}), 400
    
    quantidade = buffers[cor]
    reabasteceu = False
    
    addLog(f"SOLICITAÇÃO DE PINTURA: {quantidade} carrocerias da cor {cor}")
    
    # Mudar a cor do robô para a cor que vai pintar
    if cor_robo_atual != cor:
        addLog(f"🔄 Trocando tinta de {cor_robo_atual} para {cor}")
        cor_robo_atual = cor
        tinta_restante = ai.capacidade_tinta
        reabasteceu = True
    
    # Pintar as carrocerias
    pintadas = 0
    quantidade_original = quantidade
    
    while quantidade > 0:
        if tinta_restante == 0:
            addLog(f"Tinta acabou! Reabastecendo...")
            tinta_restante = ai.capacidade_tinta
            reabasteceu = True
        
        tinta_restante -= 1
        quantidade -= 1
        pintadas += 1
        addLog(f" Pintando {pintadas}/{quantidade_original}... Tinta restante: {tinta_restante}")
    
    # Atualizar o buffer
    buffers[cor] = quantidade
    
    # Remover carrocerias pintadas do armazenamento
    nova_lista = []
    pintadas_remover = pintadas
    for item in carrocerias_armazenadas:
        if item['cor'] == cor and pintadas_remover > 0:
            pintadas_remover -= 1
            continue
        nova_lista.append(item)
    carrocerias_armazenadas = nova_lista
    
    addLog(f"PINTURA CONCLUÍDA! {pintadas} carrocerias pintadas da cor {cor}")
    addLog(f"Tinta restante no robô: {tinta_restante}")
    
    return jsonify({
        "cor_robo_atual": cor_robo_atual,
        "tinta_restante": tinta_restante,
        "buffers": buffers,
        "pintadas": pintadas,
        "reabasteceu": reabasteceu
    })

@app.route("/api/carrocerias", methods=["GET"])
def obter_carrocerias():
    """Retorna a lista de carrocerias armazenadas com seus modelos"""
    return jsonify({
        "carrocerias": carrocerias_armazenadas,
        "total": len(carrocerias_armazenadas)
    })

@app.route("/api/estado", methods=["GET"])
def obter_estado():
    """Retorna o estado atual do robô e buffers"""
    return jsonify({
        "cor_robo_atual": cor_robo_atual,
        "tinta_restante": tinta_restante,
        "buffers": buffers
    })

@app.route("/api/reset", methods=["POST"])
def resetar_estado():
    """Reseta todo o sistema para o estado inicial"""
    global cor_robo_atual, buffers, tinta_restante, carrocerias_armazenadas
    cor_robo_atual = "branco"
    tinta_restante = 5
    for chave in buffers:
        buffers[chave] = 0
    carrocerias_armazenadas = []
    addLog("Sistema resetado para estado inicial")
    return jsonify({
        "cor_robo_atual": cor_robo_atual,
        "tinta_restante": tinta_restante,
        "buffers": buffers
    })

@app.route("/api/esvaziar", methods=["POST"])
def esvaziar_tudo():
    """Esvazia todos os buffers e pinta as carrocerias"""
    global cor_robo_atual, buffers, tinta_restante, carrocerias_armazenadas
    
    addLog("SOLICITAÇÃO: Esvaziar todos os buffers")
    total_pintadas = 0
    
    # Esvaziar todos os buffers que têm carrocerias
    for cor in list(buffers.keys()):
        if buffers[cor] > 0:
            addLog(f"Processando cor {cor} - {buffers[cor]} carrocerias")
            
            # Mudar a cor do robô para a cor atual
            if cor_robo_atual != cor:
                addLog(f"Trocando tinta de {cor_robo_atual} para {cor}")
                cor_robo_atual = cor
            
            # Calcular quantas tintas são necessárias
            if tinta_restante < buffers[cor]:
                reabastecimentos = (buffers[cor] - tinta_restante + ai.capacidade_tinta - 1) // ai.capacidade_tinta
                addLog(f"Reabastecendo {reabastecimentos}x")
                tinta_restante += reabastecimentos * ai.capacidade_tinta
            
            # Pintar todas as carrocerias desta cor
            total_pintadas += buffers[cor]
            tinta_restante -= buffers[cor]
            addLog(f"Pintadas {buffers[cor]} carrocerias da cor {cor}")
            buffers[cor] = 0
            
            # Remover carrocerias pintadas do armazenamento
            nova_lista = []
            for item in carrocerias_armazenadas:
                if item['cor'] != cor:
                    nova_lista.append(item)
            carrocerias_armazenadas = nova_lista
    
    addLog(f"TOTAL PINTADO: {total_pintadas} carrocerias")
    addLog(f"Tinta restante: {tinta_restante}")
    
    return jsonify({
        "cor_robo_atual": cor_robo_atual,
        "tinta_restante": tinta_restante,
        "buffers": buffers,
        "total_pintadas": total_pintadas
    })

@app.route("/api/sugestao", methods=["GET"])
def obter_sugestao():
    """Retorna uma sugestão da IA baseada no estado atual de TODO o sistema"""
    global cor_robo_atual, tinta_restante, buffers, carrocerias_armazenadas, ia_sugestoes
    
    # Buscar dados das linhas via query string (enviados pelo front-end)
    linhas = {
        "linha1_carrocerias": [],
        "linha2_carrocerias": [],
        "linha3_carrocerias": [],
        "linha4_carrocerias": []
    }
    
    for i in range(1, 5):
        param = request.args.get(f'linha{i}')
        if param:
            try:
                linhas[f"linha{i}_carrocerias"] = json.loads(param)
            except:
                pass
    
    # Gerar sugestão usando a IA melhorada
    sugestao_data = ia_sugestoes.gerar_sugestao(
        esteira_principal=carrocerias_armazenadas,
        linhas=linhas,
        buffers=buffers,
        cor_robo_atual=cor_robo_atual,
        tinta_restante=tinta_restante
    )
    
    return jsonify({
        "sugestao": sugestao_data["mensagem"],
        "linha_sugerida": sugestao_data["linha_sugerida"],
        "cor_sugerida": sugestao_data["cor_sugerida"],
        "prioridade": sugestao_data["prioridade"],
        "detalhes": sugestao_data["detalhes"],
        "timestamp": datetime.now().isoformat()
    })

@app.route("/api/trocar_tinta", methods=["POST"])
def trocar_tinta():
    """Troca a tinta do robô (descarta a atual)"""
    global cor_robo_atual, tinta_restante
    data = request.get_json()
    nova_cor = data.get("nova_cor")
    
    if nova_cor:
        addLog(f"Descartando tinta {cor_robo_atual} - Trocando para {nova_cor}")
        cor_robo_atual = nova_cor
        tinta_restante = 5
        return jsonify({"status": "ok", "cor_robo_atual": cor_robo_atual, "tinta_restante": tinta_restante})
    
    return jsonify({"erro": "Cor não informada"}), 400

@app.route("/api/atualizar_buffer", methods=["POST"])
def atualizar_buffer():
    """Atualiza o buffer quando uma carroceria é pintada"""
    global buffers
    data = request.get_json()
    cor = data.get("cor")
    quantidade = data.get("quantidade", 0)
    
    if cor and cor in buffers:
        buffers[cor] += quantidade
        if buffers[cor] < 0:
            buffers[cor] = 0
        return jsonify({"status": "ok", "buffers": buffers})
    
    return jsonify({"erro": "Cor não encontrada"}), 400

if __name__ == "__main__":
    print("=" * 50)
    print("ROBÔ DE PINTURA - IA SELETIVIDADE")
    print("=" * 50)
    print(f"Capacidade da tinta: {ai.capacidade_tinta} pinturas")
    print(f"Limite para esvaziamento: {ai.limite_esvaziamento} carrocerias")
    print(f"Lote mínimo para pintura: {ai.lote_minimo} carrocerias")
    print("=" * 50)
    print("  Servidor iniciado em http://localhost:5000")
    print("  Endpoints disponíveis:")
    print("   POST /api/decidir - Enviar carroceria")
    print("   POST /api/pintar - Pintar cor específica")
    print("   POST /api/trocar_tinta - Trocar tinta do robô")
    print("   POST /api/atualizar_buffer - Atualizar buffer")
    print("   POST /api/esvaziar - Esvaziar todos os buffers")
    print("   POST /api/reset - Resetar sistema")
    print("   GET  /api/estado - Ver estado atual")
    print("   GET  /api/carrocerias - Ver carrocerias armazenadas")
    print("   GET  /api/sugestao - Obter sugestão da IA (com dados das linhas)")
    print("=" * 50)
    app.run(debug=True, port=5000)