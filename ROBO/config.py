# Configurações do robô — usadas pelo main.py e pelo teste_portas.py.
# Mude as portas e medidas AQUI.

from pybricks.parameters import Port

# ---------------- AJUSTE AQUI PARA O SEU ROBÔ ----------------
PORTA_MOTOR_ESQUERDO = Port.B
PORTA_MOTOR_DIREITO = Port.C
PORTA_MOTOR_CANETA = Port.A      # motor médio que sobe/desce a caneta (se não tiver, abaixe à mão)

MOTORES_INVERTIDOS = False      # True se o robô andar para TRÁS quando deveria ir para frente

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
