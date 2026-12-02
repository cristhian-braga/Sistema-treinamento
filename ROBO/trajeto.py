# Cálculo do trajeto do robô a partir do trajeto.json exportado pelo sistema.
#
# Este arquivo NÃO usa nada do EV3, então funciona tanto no robô (MicroPython)
# quanto no computador (para testar). Por isso: sem f-strings e sem math.hypot,
# que não existem no MicroPython do EV3.
#
# Como o robô se posiciona no início:
#   coloque o centro do robô (meio entre as rodas, onde fica a caneta) em cima
#   do vértice P1 do terreno, virado na direção do vértice P2.

import math

try:
    import ujson as json
except ImportError:
    import json


def carregar(caminho):
    with open(caminho) as arquivo:
        return json.load(arquivo)


def _distancia(a, b):
    dx = b[0] - a[0]
    dy = b[1] - a[1]
    return math.sqrt(dx * dx + dy * dy)


def calcular_escala_mm(pontos, tamanho_maximo_cm):
    """Quantos mm no chão valem 1 metro do terreno, para o terreno caber no tamanho máximo.
    Recebe os pontos já na posição do robô (em metros), como tuplas (x, y)."""
    xs = [p[0] for p in pontos]
    ys = [p[1] for p in pontos]
    maior_lado = max(max(xs) - min(xs), max(ys) - min(ys))
    if maior_lado <= 0:
        raise ValueError("Terreno sem tamanho.")
    return (tamanho_maximo_cm * 10.0) / maior_lado


def para_referencia_do_robo(pontos_metros, origem, direcao, escala_mm):
    """Converte pontos do terreno (metros) para mm no chão, com o robô começando
    em (0, 0) virado para +X (na direção P1 -> P2)."""
    angulo = math.atan2(direcao["y"] - origem["y"], direcao["x"] - origem["x"])
    cos_a = math.cos(-angulo)
    sen_a = math.sin(-angulo)

    convertidos = []
    for p in pontos_metros:
        x = p["x"] - origem["x"]
        y = p["y"] - origem["y"]
        convertidos.append((
            (x * cos_a - y * sen_a) * escala_mm,
            (x * sen_a + y * cos_a) * escala_mm,
        ))
    return convertidos


def _normalizar_graus(angulo):
    while angulo > 180:
        angulo -= 360
    while angulo <= -180:
        angulo += 360
    return angulo


def gerar_comandos(dados, tamanho_maximo_cm, desenhar_terreno=False, voltar_ao_inicio=True):
    """Lista de comandos para o robô:
        ("caneta", True/False)  -> abaixar / levantar
        ("girar", graus)        -> positivo = anti-horário (para a esquerda)
        ("andar", mm)
    Devolve (comandos, escala_mm)."""
    terreno = dados["terreno"]
    construcao = dados["construcao"]

    # a escala é medida com o terreno já girado para a posição do robô
    escala = calcular_escala_mm(para_referencia_do_robo(terreno, terreno[0], terreno[1], 1.0), tamanho_maximo_cm)
    pontos_terreno = para_referencia_do_robo(terreno, terreno[0], terreno[1], escala)
    pontos_construcao = para_referencia_do_robo(construcao, terreno[0], terreno[1], escala)

    comandos = []
    estado = {"pos": (0.0, 0.0), "rumo": 0.0, "caneta": False}

    def caneta(abaixada):
        if estado["caneta"] != abaixada:
            comandos.append(("caneta", abaixada))
            estado["caneta"] = abaixada

    def ir_para(destino):
        distancia = _distancia(estado["pos"], destino)
        if distancia < 0.5:  # menos de meio milímetro: já está lá
            return
        rumo = math.atan2(destino[1] - estado["pos"][1], destino[0] - estado["pos"][0]) * 180.0 / math.pi
        giro = _normalizar_graus(rumo - estado["rumo"])
        if abs(giro) > 0.1:
            comandos.append(("girar", giro))
        comandos.append(("andar", distancia))
        estado["pos"] = destino
        estado["rumo"] = rumo

    def contornar(pontos):
        ir_para(pontos[0])
        caneta(True)
        for ponto in pontos[1:]:
            ir_para(ponto)
        ir_para(pontos[0])  # fecha o polígono
        caneta(False)

    if desenhar_terreno:
        contornar(pontos_terreno)

    contornar(pontos_construcao)

    if voltar_ao_inicio:
        ir_para((0.0, 0.0))
        giro = _normalizar_graus(0.0 - estado["rumo"])
        if abs(giro) > 0.1:
            comandos.append(("girar", giro))

    return comandos, escala


def simular(comandos):
    """Refaz os comandos no computador e devolve as linhas desenhadas (para testes)."""
    x, y, rumo = 0.0, 0.0, 0.0
    caneta_abaixada = False
    linhas = []
    for comando, valor in comandos:
        if comando == "caneta":
            caneta_abaixada = valor
        elif comando == "girar":
            rumo += valor
        elif comando == "andar":
            nx = x + valor * math.cos(rumo * math.pi / 180.0)
            ny = y + valor * math.sin(rumo * math.pi / 180.0)
            if caneta_abaixada:
                linhas.append(((x, y), (nx, ny)))
            x, y = nx, ny
    return linhas, (x, y), rumo
