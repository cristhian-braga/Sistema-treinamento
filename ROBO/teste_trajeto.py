# Testes do trajeto, para rodar NO COMPUTADOR (não no robô):
#     python teste_trajeto.py
import math
import os
import sys
import types

PASTA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PASTA)
import trajeto  # noqa: E402

TOLERANCIA_MM = 0.01


def perto(a, b):
    return abs(a[0] - b[0]) < TOLERANCIA_MM and abs(a[1] - b[1]) < TOLERANCIA_MM


def esperado_em_mm(dados, pontos, escala):
    return trajeto.para_referencia_do_robo(pontos, dados["terreno"][0], dados["terreno"][1], escala)


def testar_desenho(dados, nome, desenhar_terreno=False):
    comandos, escala = trajeto.gerar_comandos(dados, 60, desenhar_terreno=desenhar_terreno)
    linhas, posicao_final, rumo_final = trajeto.simular(comandos)

    esperadas = []
    grupos = [dados["construcao"]]
    if desenhar_terreno:
        grupos.insert(0, dados["terreno"])
    for grupo in grupos:
        pts = esperado_em_mm(dados, grupo, escala)
        for i in range(len(pts)):
            esperadas.append((pts[i], pts[(i + 1) % len(pts)]))

    assert len(linhas) == len(esperadas), (nome, len(linhas), len(esperadas))
    for (a, b), (ea, eb) in zip(linhas, esperadas):
        assert perto(a, ea) and perto(b, eb), (nome, a, b, ea, eb)

    assert perto(posicao_final, (0, 0)), (nome, "não voltou ao início", posicao_final)
    assert abs(((rumo_final + 180) % 360) - 180) < 0.01, (nome, "rumo final", rumo_final)
    assert all(abs(v) <= 180 for c, v in comandos if c == "girar"), (nome, "giro maior que 180")
    assert comandos.count(("caneta", True)) == len(grupos)

    xs = [p[0] for g in grupos for p in esperado_em_mm(dados, g, escala)]
    ys = [p[1] for g in grupos for p in esperado_em_mm(dados, g, escala)]
    tamanho = max(max(xs) - min(xs), max(ys) - min(ys))
    assert tamanho <= 600 + 0.01 if desenhar_terreno else True, (nome, "desenho maior que 60 cm", tamanho)
    print("OK  {:<28} {:>3} comandos, 1 m = {:5.1f} mm, desenho ocupa {:.0f} mm".format(
        nome, len(comandos), escala, tamanho))


def pts(lista):
    return [{"x": x, "y": y} for x, y in lista]


exemplo = trajeto.carregar(os.path.join(PASTA, "trajeto.json"))
testar_desenho(exemplo, "exemplo em L")
testar_desenho(exemplo, "exemplo em L + terreno", desenhar_terreno=True)

# terreno girado e fora da origem (P1->P2 não alinhado com o eixo X)
girado = {
    "terreno": pts([(10, 5), (30, 20), (18, 36), (-2, 21)]),
    "construcao": pts([(12, 9), (27, 20), (18, 32), (3, 21)]),
}
testar_desenho(girado, "terreno girado")
testar_desenho(girado, "terreno girado + terreno", desenhar_terreno=True)

# terreno cadastrado no sentido horário
horario = {
    "terreno": pts([(0, 0), (0, 20), (15, 20), (15, 0)]),
    "construcao": pts([(2, 2), (2, 18), (13, 18), (13, 2)]),
}
testar_desenho(horario, "sentido horário")

# terreno torto: o desenho do terreno inteiro tem que caber em 60 cm
torto = {"terreno": pts([(0, 0), (30, 30), (0, 60), (-30, 30)]), "construcao": pts([(0, 10), (20, 30), (0, 50), (-20, 30)])}
testar_desenho(torto, "terreno torto + terreno", desenhar_terreno=True)

# o maior lado do terreno vira exatamente TAMANHO_MAXIMO_CM
_, escala = trajeto.gerar_comandos(exemplo, 60)
assert abs(escala * 30 - 600) < 1e-6  # lado maior do exemplo = 30 m -> 600 mm
print("OK  escala: 30 m -> 600 mm")


# ---- roda o main.py com um EV3 "falso" para achar erros de código ----
registro = []


class Falso:
    def __init__(self, *a, **k):
        self.screen = types.SimpleNamespace(clear=lambda: None, print=lambda *t: registro.append(("tela",) + t))
        self.speaker = types.SimpleNamespace(beep=lambda *a: None)
        self._apertos = [["CENTER"], []]
        self.buttons = types.SimpleNamespace(pressed=self._pressed)

    def _pressed(self):
        return self._apertos.pop(0) if self._apertos else []


class MotorFalso:
    def __init__(self, porta):
        self.porta = porta

    def run_angle(self, vel, ang):
        registro.append(("caneta_motor", ang))

    def stop(self):
        pass


class DriveBaseFalso:
    def __init__(self, *a):
        pass

    def settings(self, *a):
        pass

    def turn(self, g):
        registro.append(("turn", g))

    def straight(self, d):
        registro.append(("straight", d))

    def stop(self):
        pass


modulos = {
    "pybricks": types.ModuleType("pybricks"),
    "pybricks.hubs": types.SimpleNamespace(EV3Brick=Falso),
    "pybricks.ev3devices": types.SimpleNamespace(Motor=MotorFalso),
    "pybricks.parameters": types.SimpleNamespace(
        Port=types.SimpleNamespace(A="A", B="B", C="C", D="D"),
        Button=types.SimpleNamespace(CENTER="CENTER", LEFT="LEFT"),
    ),
    "pybricks.robotics": types.SimpleNamespace(DriveBase=DriveBaseFalso),
    "pybricks.tools": types.SimpleNamespace(wait=lambda ms: None),
}
sys.modules.update(modulos)
cwd = os.getcwd()
os.chdir(PASTA)
try:
    import main  # noqa: E402,F401  (roda o programa)
finally:
    os.chdir(cwd)

giros = [v for c, v in registro if c == "turn"]
retas = [v for c, v in registro if c == "straight"]
canetas = [v for c, v in registro if c == "caneta_motor"]
comandos, _ = trajeto.gerar_comandos(exemplo, 60)
assert giros == [-v for c, v in comandos if c == "girar"], "sinal do giro errado"
assert retas == [v for c, v in comandos if c == "andar"]
assert canetas == [90, -90], canetas
print("OK  main.py com EV3 falso: {} giros, {} retas, caneta desceu e subiu".format(len(giros), len(retas)))
print("\nTodos os testes passaram.")
