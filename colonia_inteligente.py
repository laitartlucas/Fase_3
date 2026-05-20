# ============================================================
# Sistema de Gestão da Colônia Inteligente
# Organização | Decisão | Previsão | Análise
# ============================================================

# ========================= DADOS ===========================
#
# Estrutura hierárquica principal:
#   dados_colonia
#   ├── energia
#   │   ├── geracao / consumo / reserva  (listas e valor simples)
#   │   └── fontes
#   │       ├── solar   (status, capacidade_maxima)
#   │       └── eolico  (status, capacidade_maxima)
#   ├── clima
#   │   ├── vento        (lista)
#   │   └── temperatura  (lista)
#   └── sistemas
#       ├── suporte_vida  (prioridade 1 — nunca desligar)
#       ├── iluminacao    (prioridade 2)
#       ├── climatizacao  (prioridade 3)
#       └── pesquisa      (prioridade 4 — primeiro a desligar)

dados_colonia = {
    "energia": {
        "geracao": [],
        "consumo": [],
        "reserva": 0,
        "fontes": {
            "solar":  {"status": "ligado", "capacidade_maxima": 60},
            "eolico": {"status": "ligado", "capacidade_maxima": 40}
        }
    },
    "clima": {
        "vento": [],
        "temperatura": []
    },
    "sistemas": {
        "suporte_vida": {"status": "ligado", "prioridade": 1},
        "iluminacao":   {"status": "ligado", "prioridade": 2},
        "climatizacao": {"status": "ligado", "prioridade": 3},
        "pesquisa":     {"status": "ligado", "prioridade": 4}
    }
}

# Histórico fixo usado pelo modelo de regressão (vento km/h -> energia eólica)
HIST_VENTO   = [8, 10, 12, 15, 18, 20]
HIST_ENERGIA = [20, 25, 30, 38, 45, 50]


# =================== ORGANIZAÇÃO DE DADOS ==================

def registrar_leitura(geracao, consumo, vento, temperatura):
    """Armazena uma nova leitura de sensores na estrutura de dados da colônia."""
    dados_colonia["energia"]["geracao"].append(geracao)
    dados_colonia["energia"]["consumo"].append(consumo)
    dados_colonia["clima"]["vento"].append(vento)
    dados_colonia["clima"]["temperatura"].append(temperatura)


# ==================== LÓGICA DE DECISÃO ====================

def _desligar_proximo_nao_essencial():
    """Desliga o sistema de menor prioridade que ainda estiver ligado (exceto suporte à vida)."""
    sistemas_por_prioridade = sorted(
        dados_colonia["sistemas"].items(),
        key=lambda kv: kv[1]["prioridade"],
        reverse=True
    )
    for nome, info in sistemas_por_prioridade:
        if info["prioridade"] > 1 and info["status"] == "ligado":
            dados_colonia["sistemas"][nome]["status"] = "desligado"
            return f"ACAO: Sistema '{nome}' desligado para economizar energia"

    return None


def tomar_decisao():
    """
    Avalia o estado atual da colônia e retorna uma lista de decisões/alertas.

    Regras aplicadas:
      1. Energia baixa (<50) E consumo alto  -> ativar modo economia, desligar não-essenciais
      2. Consumo > geração                   -> usar reserva ou emitir alerta de risco
      3. Excedente (geração - consumo > 20)  -> armazenar energia na reserva
      4. Suporte à vida desligado            -> reativar imediatamente (crítico)
    """
    if not dados_colonia["energia"]["geracao"]:
        return ["INFO: Nenhum dado registrado ainda."]

    geracao = dados_colonia["energia"]["geracao"][-1]
    consumo = dados_colonia["energia"]["consumo"][-1]
    reserva = dados_colonia["energia"]["reserva"]
    decisoes = []

    # Regra 1: energia baixa E consumo alto -> modo economia
    if geracao < 50 and consumo > geracao:
        decisoes.append(
            "ALERTA CRITICO: Energia baixa e consumo alto -> ativar modo economia"
        )
        acao = _desligar_proximo_nao_essencial()
        if acao:
            decisoes.append(acao)

    # Regra 2: consumo supera geração -> usar reserva ou alertar risco
    if consumo > geracao:
        deficit = consumo - geracao
        if reserva >= deficit:
            dados_colonia["energia"]["reserva"] -= deficit
            decisoes.append(
                f"INFO: Deficit de {deficit} coberto pela reserva. "
                f"Reserva restante: {dados_colonia['energia']['reserva']}"
            )
        else:
            decisoes.append(
                "ALERTA: Consumo maior que geracao -> RISCO de falta de energia"
            )

    # Regra 3: excedente significativo -> armazenar na reserva
    elif geracao > consumo + 20:
        excedente = geracao - consumo
        dados_colonia["energia"]["reserva"] += excedente
        decisoes.append(
            f"SUGESTAO: Armazenar {excedente} unidades excedentes. "
            f"Reserva: {dados_colonia['energia']['reserva']}"
        )

    # Regra 4: suporte à vida desligado -> reativar imediatamente
    if dados_colonia["sistemas"]["suporte_vida"]["status"] == "desligado":
        decisoes.append(
            "CRITICO: Suporte a vida desligado -> reativando imediatamente"
        )
        dados_colonia["sistemas"]["suporte_vida"]["status"] = "ligado"

    if not decisoes:
        decisoes.append("INFO: Colonia operando em condicoes normais")

    return decisoes


# ================ PREVISÃO POR REGRESSÃO LINEAR ============

def _regressao_linear(x, y):
    """
    Calcula os coeficientes m (inclinação) e b (intercepto) pelo método dos
    mínimos quadrados, sem uso de bibliotecas externas.

    Fórmulas:
        m = (n·Σxy  -  Σx·Σy) / (n·Σx²  -  (Σx)²)
        b = (Σy  -  m·Σx)     /  n
    """
    n = len(x)
    soma_x  = sum(x)
    soma_y  = sum(y)
    soma_xy = sum(x[i] * y[i] for i in range(n))
    soma_x2 = sum(xi ** 2 for xi in x)

    m = (n * soma_xy - soma_x * soma_y) / (n * soma_x2 - soma_x ** 2)
    b = (soma_y - m * soma_x) / n
    return m, b


def prever_energia_eolica(vento_futuro):
    """Estima a energia eólica gerada para uma dada velocidade de vento (km/h)."""
    m, b = _regressao_linear(HIST_VENTO, HIST_ENERGIA)
    return round(m * vento_futuro + b, 2)


# ==================== ANÁLISE ENERGÉTICA ===================

def analisar_energia():
    """Compara geração, consumo e reserva e retorna um resumo com diagnóstico."""
    if not dados_colonia["energia"]["geracao"]:
        return "  Nenhum dado registrado ainda."

    geracao = dados_colonia["energia"]["geracao"][-1]
    consumo = dados_colonia["energia"]["consumo"][-1]
    reserva = dados_colonia["energia"]["reserva"]

    if consumo > geracao:
        situacao = "ALERTA - Consumo maior que geracao"
    elif geracao > consumo + 20:
        situacao = "SUGESTAO - Armazenar energia excedente"
    elif geracao > consumo:
        situacao = "OK - Geracao maior que consumo"
    else:
        situacao = "OK - Geracao e consumo equilibrados"

    return (
        f"  Geracao : {geracao} unidades\n"
        f"  Consumo : {consumo} unidades\n"
        f"  Reserva : {reserva} unidades\n"
        f"  Situacao: {situacao}"
    )


# ======================= UTILITÁRIOS =======================

def exibir_sistemas():
    """Exibe o status atual de todos os sistemas da colônia."""
    print("  Status dos sistemas:")
    for nome, info in dados_colonia["sistemas"].items():
        tag = "ON " if info["status"] == "ligado" else "OFF"
        print(f"    [{tag}] {nome:<16} prioridade {info['prioridade']}")


def cabecalho(titulo):
    print(f"\n{'=' * 54}")
    print(f"  {titulo}")
    print(f"{'=' * 54}")


# ========================== MAIN ===========================

if __name__ == "__main__":

    cabecalho("Simulacao 1 - Condicoes normais")
    registrar_leitura(geracao=70, consumo=40, vento=15, temperatura=25)
    for d in tomar_decisao():
        print(f"  > {d}")
    print("\n  Analise energetica:")
    print(analisar_energia())
    exibir_sistemas()

    cabecalho("Simulacao 2 - Energia baixa e consumo alto")
    registrar_leitura(geracao=40, consumo=70, vento=8, temperatura=20)
    for d in tomar_decisao():
        print(f"  > {d}")
    print("\n  Analise energetica:")
    print(analisar_energia())
    exibir_sistemas()

    cabecalho("Simulacao 3 - Excedente de energia")
    registrar_leitura(geracao=90, consumo=30, vento=20, temperatura=28)
    for d in tomar_decisao():
        print(f"  > {d}")
    print("\n  Analise energetica:")
    print(analisar_energia())
    exibir_sistemas()

    cabecalho("Simulacao 4 - Suporte a vida desligado (critico)")
    dados_colonia["sistemas"]["suporte_vida"]["status"] = "desligado"
    registrar_leitura(geracao=60, consumo=50, vento=12, temperatura=22)
    for d in tomar_decisao():
        print(f"  > {d}")
    print("\n  Analise energetica:")
    print(analisar_energia())
    exibir_sistemas()

    cabecalho("Simulacao 5 - Previsao de energia eolica")
    print("  Vento (km/h)  ->  Energia eolica prevista")
    for v in [8, 11, 15, 20]:
        print(f"    Vento = {v:2}  ->  {prever_energia_eolica(v)} unidades")
