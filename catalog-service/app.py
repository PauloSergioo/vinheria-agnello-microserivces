from flask import Flask, jsonify, request
import jwt, datetime

app = Flask(__name__)
SECRET_KEY = "vinheria-secret-2024"

vinhos = [
    {"id": 1, "nome": "Malbec Reserva", "preco": 89.90, "estoque": 50},
    {"id": 2, "nome": "Chardonnay Clássico", "preco": 65.00, "estoque": 30},
    {"id": 3, "nome": "Cabernet Sauvignon", "preco": 120.00, "estoque": 20},
]

def verificar_token(req):
    token = req.headers.get("Authorization", "").replace("Bearer ", "")
    try:
        jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return True
    except:
        return False

@app.route("/token", methods=["POST"])
def gerar_token():
    token = jwt.encode({"user": "servico", "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=1)}, SECRET_KEY, algorithm="HS256")
    return jsonify({"token": token})

@app.route("/vinhos", methods=["GET"])
def listar_vinhos():
    if not verificar_token(request):
        return jsonify({"erro": "Não autorizado"}), 401
    return jsonify(vinhos)

@app.route("/vinhos/<int:id>", methods=["GET"])
def buscar_vinho(id):
    if not verificar_token(request):
        return jsonify({"erro": "Não autorizado"}), 401
    vinho = next((v for v in vinhos if v["id"] == id), None)
    return jsonify(vinho) if vinho else (jsonify({"erro": "Não encontrado"}), 404)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)