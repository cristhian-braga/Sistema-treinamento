#!/usr/bin/env pybricks-micropython
# Programa do robô EV3: marca com a caneta a área construível do terreno.
#
# Antes de rodar:
#   1. No sistema (Histórico), clique em "Baixar p/ robô" e salve o arquivo
#      trajeto.json nesta pasta ROBO (substituindo o de exemplo).
#   2. Coloque o robô com o centro (entre as rodas, onde fica a caneta) em cima
#      do ponto P1 do terreno, virado na direção do ponto P2.
#   3. No VS Code: aba do EV3 > conectar no robô > F5 (Download and Run).
#   4. No robô, aperte o botão do MEIO para começar.

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import Motor
from pybricks.parameters import Port, Button
from pybricks.robotics import DriveBase
from pybricks.tools import wait

import trajeto

# ---------------- AJUSTE AQUI PARA O SEU ROBÔ ----------------
PORTA_MOTOR_ESQUERDO = Port.B
PORTA_MOTOR_DIREITO = Port.C
PORTA_MOTOR_CANETA = Port.A      # motor médio que sobe/desce a caneta (se não tiver, abaixe à mão)

DIAMETRO_RODA_MM = 55.5          # roda padrão do kit EV3 Education
DISTANCIA_ENTRE_RODAS_MM = 104   # medida do centro de uma roda ao centro da outra

ANGULO_CANETA = 90               # quanto o motor da caneta gira para abaixar (graus)
VELOCIDADE_CANETA = 200          # graus/s

TAMANHO_MAXIMO_CM = 60           # o maior lado do terreno vira este tamanho no chão
DESENHAR_TERRENO = False         # True = também desenha o contorno do terreno
VOLTAR_AO_INICIO = True          # volta para P1 no final

VELOCIDADE_RETA = 100            # mm/s  (mais devagar = mais preciso)
VELOCIDADE_GIRO = 60             # graus/s

ARQUIVO_TRAJETO = "trajeto.json"
# --------------------------------------------------------------

ev3 = EV3Brick()


def mostrar(*linhas):
    ev3.screen.clear()
    for linha in linhas:
        ev3.screen.print(linha)


def esperar_botao_meio():
    while Button.CENTER not in ev3.buttons.pressed():
        wait(20)
    while Button.CENTER in ev3.buttons.pressed():
        wait(20)


def carregar_trajeto():
    for caminho in (ARQUIVO_TRAJETO, "/home/robot/ROBO/" + ARQUIVO_TRAJETO):
        try:
            return trajeto.carregar(caminho)
        except OSError:
            pass
    mostrar("ERRO:", "trajeto.json", "nao encontrado")
    ev3.speaker.beep(200, 800)
    wait(5000)
    raise SystemExit


try:
    motor_caneta = Motor(PORTA_MOTOR_CANETA)
except OSError:
    motor_caneta = None  # sem motor: a caneta é abaixada/levantada à mão


def mover_caneta(abaixar):
    if motor_caneta is not None:
        angulo = ANGULO_CANETA if abaixar else -ANGULO_CANETA
        motor_caneta.run_angle(VELOCIDADE_CANETA, angulo)
        return
    mostrar("ABAIXE a caneta" if abaixar else "LEVANTE a caneta", "", "e aperte o botao", "do meio")
    ev3.speaker.beep(800 if abaixar else 500, 200)
    esperar_botao_meio()


def main():
    dados = carregar_trajeto()
    comandos, escala_mm = trajeto.gerar_comandos(
        dados, TAMANHO_MAXIMO_CM, DESENHAR_TERRENO, VOLTAR_AO_INICIO
    )

    motor_esquerdo = Motor(PORTA_MOTOR_ESQUERDO)
    motor_direito = Motor(PORTA_MOTOR_DIREITO)
    robo = DriveBase(motor_esquerdo, motor_direito, DIAMETRO_RODA_MM, DISTANCIA_ENTRE_RODAS_MM)
    robo.settings(VELOCIDADE_RETA, VELOCIDADE_RETA, VELOCIDADE_GIRO, VELOCIDADE_GIRO)

    mostrar(
        "Terreno #{}".format(dados.get("id", "?")),
        "Area: {:.1f} m2".format(dados.get("areaConstruivel", 0)),
        "1 m = {:.1f} mm".format(escala_mm),
        "Robo em P1, virado",
        "para P2.",
        "",
        "Botao do MEIO",
        "para comecar",
    )
    ev3.speaker.beep()
    esperar_botao_meio()
    mostrar("Marcando a area...")

    total = len(comandos)
    caneta_abaixada = False
    for indice, (comando, valor) in enumerate(comandos):
        if Button.LEFT in ev3.buttons.pressed():  # botão da esquerda = parar
            mostrar("Parado pelo botao")
            break
        if comando == "caneta":
            mover_caneta(valor)
            caneta_abaixada = valor
            mostrar("Marcando a area...", "{}/{}".format(indice + 1, total))
        elif comando == "girar":
            # no trajeto, positivo = anti-horário; no DriveBase, positivo = horário
            robo.turn(-valor)
        elif comando == "andar":
            robo.straight(valor)

    robo.stop()
    if caneta_abaixada:  # se parou no meio, não deixa a caneta riscando
        mover_caneta(False)
    if motor_caneta is not None:
        motor_caneta.stop()
    mostrar("Pronto!")
    ev3.speaker.beep(1000, 300)
    wait(3000)


main()
