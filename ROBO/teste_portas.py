#!/usr/bin/env pybricks-micropython
# Teste das portas do robô.
# No VS Code: Ctrl+Shift+D, escolha "Testar portas" no menu de cima e aperte F5.
#
# 1. Mostra o que está ligado em cada porta.
# 2. Gira cada motor separado, para você ver qual é a roda esquerda, a direita e a caneta.
# 3. Anda 10 cm para frente e gira 90° para a esquerda (confere sentido e medidas).
# As portas e medidas vêm do config.py.

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import Motor
from pybricks.parameters import Port, Button, Direction
from pybricks.robotics import DriveBase
from pybricks.tools import wait

from config import *  # noqa: F401,F403

ev3 = EV3Brick()
PORTAS = (("A", Port.A), ("B", Port.B), ("C", Port.C), ("D", Port.D))


def funcao_da_porta(porta):
    if porta == PORTA_MOTOR_ESQUERDO:
        return "roda ESQUERDA"
    if porta == PORTA_MOTOR_DIREITO:
        return "roda DIREITA"
    if porta == PORTA_MOTOR_CANETA:
        return "CANETA"
    return "nao usada"


def mostrar(*linhas):
    ev3.screen.clear()
    for linha in linhas:
        ev3.screen.print(linha)


def esperar_botao_meio():
    while Button.CENTER not in ev3.buttons.pressed():
        wait(20)
    while Button.CENTER in ev3.buttons.pressed():
        wait(20)


# 1. o que está ligado (rodas já criadas com o sentido do config)
sentido_rodas = Direction.COUNTERCLOCKWISE if MOTORES_INVERTIDOS else Direction.CLOCKWISE
motores = {}
linhas = ["PORTAS:"]
for nome, porta in PORTAS:
    try:
        if porta in (PORTA_MOTOR_ESQUERDO, PORTA_MOTOR_DIREITO):
            motores[nome] = (porta, Motor(porta, sentido_rodas))
        else:
            motores[nome] = (porta, Motor(porta))
        linhas.append("{}: motor".format(nome))
    except OSError:
        linhas.append("{}: vazia".format(nome))
linhas += ["", "Botao do MEIO", "para continuar"]
mostrar(*linhas)
ev3.speaker.beep()
esperar_botao_meio()

# 2. um motor de cada vez
for nome in sorted(motores):
    porta, motor = motores[nome]
    mostrar("Porta {}".format(nome), "config: {}".format(funcao_da_porta(porta)), "", "girando...")
    motor.run_angle(300, 180)
    motor.run_angle(300, -180)
    mostrar("Porta {}".format(nome), "config: {}".format(funcao_da_porta(porta)), "", "Confere?", "Botao do MEIO")
    esperar_botao_meio()

# 3. teste de movimento
por_porta = dict((porta, motor) for porta, motor in motores.values())
if PORTA_MOTOR_ESQUERDO in por_porta and PORTA_MOTOR_DIREITO in por_porta:
    robo = DriveBase(por_porta[PORTA_MOTOR_ESQUERDO], por_porta[PORTA_MOTOR_DIREITO],
                     DIAMETRO_RODA_MM, DISTANCIA_ENTRE_RODAS_MM)
    robo.settings(VELOCIDADE_RETA, VELOCIDADE_RETA, VELOCIDADE_GIRO, VELOCIDADE_GIRO)

    mostrar("Teste de movimento:", "10 cm para FRENTE", "e 90 graus para a", "ESQUERDA", "", "Botao do MEIO")
    esperar_botao_meio()
    robo.straight(100)
    robo.turn(-90)  # no DriveBase, negativo = esquerda
    robo.stop()
    mostrar("Andou p/ tras?", " MOTORES_INVERTIDOS", "Girou p/ direita?", " troque as portas", " das rodas",
            "Distancia errada?", " DIAMETRO_RODA_MM")
else:
    mostrar("Faltam os motores", "das rodas nas portas", "do config.py")

ev3.speaker.beep(1000, 300)
esperar_botao_meio()
