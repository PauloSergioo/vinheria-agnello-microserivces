from flask import Flask, jsonify, request
import jwt, datetime, requests

app = Flask(__name__)
SECRET_KEY = "vinheria-secret-2024"
CATALOG_URL = "http://catalog-service:5001"

pedidos = []

def gerar_token():
    return jwt.encode({"user": "order-service", "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=1)}, SECRET_KEY, algorithm="HS256")

def verificar_token(req):
    token = req.headers.get("Authorization", "").replace("Bearer ", "")
    try:
        jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return True
    except:
        return False

@app.route("/token", methods=["POST"])
def token():
    t = gerar_token()
    return jsonify({"token": t})

@app.route("/pedidos", methods=["GET"])
def listar_pedidos():
    if not verificar_token(request):
        return jsonify({"erro": "Não autorizado"}), 401
    return jsonify(pedidos)

@app.route("/pedidos", methods=["POST"])
def criar_pedido():
    if not verificar_token(request):
        return jsonify({"erro": "Não autorizado"}), 401
    dados = request.json
    token = gerar_token()
    resp = requests.get(f"{CATALOG_URL}/vinhos/{dados['vinho_id']}", headers={"Authorization": f"Bearer {token}"})
    if resp.status_code != 200:
        return jsonify({"erro": "Vinho não encontrado"}), 404
    vinho = resp.json()
    pedido = {
        "id": len(pedidos) + 1,
        "vinho": vinho["nome"],
        "preco": vinho["preco"],
        "quantidade": dados.get("quantidade", 1),
        "status": "confirmado"
    }
    pedidos.append(pedido)
    return jsonify(pedido), 201

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002)