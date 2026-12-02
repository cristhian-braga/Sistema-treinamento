"""Servidor do Sistema de Levantamento de Terreno.

Como rodar (na pasta do projeto):
    python BACK/CODE_PY/app.py
Depois abra http://127.0.0.1:8000
"""
import json
import os
import secrets
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "DB" / "API"))

import mysql.connector  # noqa: E402
from flask import Flask, jsonify, redirect, render_template, request, session, url_for  # noqa: E402

from apiPonte import conectar, criar_banco  # noqa: E402
from login import auth, login_obrigatorio  # noqa: E402

app = Flask(
    __name__,
    template_folder=str(RAIZ / "TPL" / "HTML"),
    static_folder=str(RAIZ / "TPL"),
    static_url_path="",  # /CSS/... e /JS/... servem os arquivos de TPL
)
app.secret_key = os.environ.get("FLASK_SECRET", secrets.token_hex(32))
app.register_blueprint(auth)


@app.errorhandler(mysql.connector.Error)
def erro_banco(erro):
    app.logger.error("Erro no MySQL: %s", erro)
    mensagem = "Não foi possível acessar o banco de dados. Verifique se o MySQL (WAMP) está ligado."
    if request.path.startswith("/api/"):
        return jsonify({"erro": mensagem}), 500
    return render_template("login.html", erro=mensagem), 500


@app.route("/")
def inicio():
    return redirect(url_for("area") if "usuario_id" in session else url_for("auth.login"))


@app.route("/area")
@login_obrigatorio
def area():
    return render_template("area.html", nome=session["nome"])


@app.route("/historico")
@login_obrigatorio
def historico():
    return render_template("historico.html", nome=session["nome"])


# ---------- API dos terrenos ----------

def _lista_pontos(valor):
    """Valida uma lista de pontos [{x, y}, ...] com pelo menos 3 itens."""
    if not isinstance(valor, list) or len(valor) < 3:
        raise ValueError
    return [{"x": float(p["x"]), "y": float(p["y"])} for p in valor]


def _terreno_para_json(linha):
    return {
        "id": linha["id"],
        "vertices": json.loads(linha["vertices"]),
        "verticesConstrucao": json.loads(linha["vertices_construcao"]),
        "ladoFrente": linha["lado_frente"],
        "anguloNorte": float(linha["angulo_norte"]),
        "recuoFrontal": float(linha["recuo_frontal"]),
        "recuoLateralFundo": float(linha["recuo_lateral_fundo"]),
        "taxaOcupacao": float(linha["taxa_ocupacao"]),
        "areaTotal": float(linha["area_total"]),
        "areaConstruivel": float(linha["area_construivel"]),
        "perimetro": float(linha["perimetro"]),
        "criadoEm": linha["criado_em"].strftime("%d/%m/%Y %H:%M"),
    }


@app.route("/api/terrenos", methods=["GET"])
@login_obrigatorio
def listar_terrenos():
    conn = conectar()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM terrenos WHERE usuario_id = %s ORDER BY criado_em DESC, id DESC",
            (session["usuario_id"],),
        )
        return jsonify([_terreno_para_json(l) for l in cursor.fetchall()])
    finally:
        conn.close()


@app.route("/api/terrenos/<int:terreno_id>", methods=["GET"])
@login_obrigatorio
def obter_terreno(terreno_id):
    conn = conectar()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM terrenos WHERE id = %s AND usuario_id = %s",
            (terreno_id, session["usuario_id"]),
        )
        linha = cursor.fetchone()
    finally:
        conn.close()
    if not linha:
        return jsonify({"erro": "Terreno não encontrado."}), 404
    return jsonify(_terreno_para_json(linha))


@app.route("/api/terrenos", methods=["POST"])
@login_obrigatorio
def salvar_terreno():
    dados = request.get_json(silent=True) or {}
    try:
        valores = (
            session["usuario_id"],
            json.dumps(_lista_pontos(dados.get("vertices"))),
            json.dumps(_lista_pontos(dados.get("verticesConstrucao"))),
            int(dados.get("ladoFrente", 0)),
            float(dados.get("anguloNorte", 0)),
            float(dados.get("recuoFrontal", 0)),
            float(dados.get("recuoLateralFundo", 0)),
            float(dados.get("taxaOcupacao", 0)),
            float(dados["areaTotal"]),
            float(dados["areaConstruivel"]),
            float(dados["perimetro"]),
        )
    except (KeyError, TypeError, ValueError):
        return jsonify({"erro": "Dados do terreno inválidos."}), 400

    conn = conectar()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO terrenos (usuario_id, vertices, vertices_construcao, lado_frente, angulo_norte,
                   recuo_frontal, recuo_lateral_fundo, taxa_ocupacao, area_total, area_construivel, perimetro)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            valores,
        )
        conn.commit()
        return jsonify({"id": cursor.lastrowid}), 201
    finally:
        conn.close()


@app.route("/api/terrenos/<int:terreno_id>/robo", methods=["GET"])
@login_obrigatorio
def exportar_trajeto_robo(terreno_id):
    """Baixa o trajeto.json que vai para a pasta ROBO e depois para o EV3."""
    conn = conectar()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM terrenos WHERE id = %s AND usuario_id = %s",
            (terreno_id, session["usuario_id"]),
        )
        linha = cursor.fetchone()
    finally:
        conn.close()
    if not linha:
        return jsonify({"erro": "Terreno não encontrado."}), 404

    terreno = _terreno_para_json(linha)
    trajeto = {
        "id": terreno["id"],
        "criadoEm": terreno["criadoEm"],
        "unidade": "metros",
        "areaTotal": terreno["areaTotal"],
        "areaConstruivel": terreno["areaConstruivel"],
        "terreno": terreno["vertices"],
        "construcao": terreno["verticesConstrucao"],
    }
    resposta = app.response_class(
        json.dumps(trajeto, ensure_ascii=False, indent=2),
        mimetype="application/json",
    )
    resposta.headers["Content-Disposition"] = "attachment; filename=trajeto.json"
    return resposta


@app.route("/api/terrenos/<int:terreno_id>", methods=["DELETE"])
@login_obrigatorio
def excluir_terreno(terreno_id):
    conn = conectar()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM terrenos WHERE id = %s AND usuario_id = %s",
            (terreno_id, session["usuario_id"]),
        )
        conn.commit()
        apagou = cursor.rowcount > 0
    finally:
        conn.close()
    if not apagou:
        return jsonify({"erro": "Terreno não encontrado."}), 404
    return jsonify({"ok": True})


if __name__ == "__main__":
    try:
        criar_banco()
        print("Banco 'sistema_terreno' pronto.")
    except mysql.connector.Error as erro:
        print("ATENÇÃO: não consegui conectar ao MySQL:", erro)
        print("Ligue o WAMP (ícone verde) e rode de novo.")
    porta = int(os.environ.get("PORTA", "8000"))
    print(f"Abra no navegador: http://127.0.0.1:{porta}")
    app.run(host="127.0.0.1", port=porta, debug=True)
