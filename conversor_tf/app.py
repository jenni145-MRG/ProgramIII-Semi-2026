"""Servidor Flask del conversor °C -> °F.

Uso:  python app.py   y abrir  http://127.0.0.1:5000
"""
import os
import numpy as np
import tensorflow as tf
from flask import Flask, request, jsonify, send_from_directory

from entrenar_modelos import BASE_DIR, MODEL_FILES, entrenar_todos

app = Flask(__name__)

# CORS manual (no necesita instalar flask-cors): permite abrir index.html desde Live Server
@app.after_request
def agregar_cors(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
    resp.headers["Access-Control-Allow-Methods"] = "POST, GET, OPTIONS"
    return resp

loaded_models = {}


def get_model(model_name):
    if model_name not in MODEL_FILES:
        raise ValueError(f"Modelo no soportado: {model_name}")

    if model_name not in loaded_models:
        # Si faltan los .keras, se entrenan automáticamente
        if not all(os.path.exists(p) for p in MODEL_FILES.values()):
            print("Faltan modelos .keras, entrenando...")
            entrenar_todos()
        loaded_models[model_name] = tf.keras.models.load_model(MODEL_FILES[model_name])

    return loaded_models[model_name]


@app.route("/")
def index():
    return send_from_directory(BASE_DIR, "index.html")


@app.route("/predict", methods=["POST", "OPTIONS"])
def predict():
    if request.method == "OPTIONS":
        return ("", 204)
    data = request.get_json(silent=True) or {}
    model_name = data.get("model", "pepipto2.0")

    if "celsius" not in data:
        return jsonify({"error": "Debes enviar el valor 'celsius'."}), 400

    try:
        celsius = float(data["celsius"])
    except (TypeError, ValueError):
        return jsonify({"error": "El valor de Celsius debe ser numérico."}), 400

    try:
        model = get_model(model_name)
        pred = model.predict(np.array([[celsius]], dtype="float32"), verbose=0)
        fahrenheit = float(pred[0][0])
        peso, sesgo = model.layers[0].get_weights()
        m, b = float(peso[0][0]), float(sesgo[0])

        return jsonify({
            "model": model_name,
            "celsius": celsius,
            "fahrenheit": round(fahrenheit, 4),
            "exact_fahrenheit": round(celsius * 1.8 + 32, 4),
            "formula": f"F = C * {m:.4f} + {b:.4f}",
        })
    except ValueError as err:
        return jsonify({"error": str(err)}), 400
    except Exception as err:
        return jsonify({"error": f"Error interno al predecir: {err}"}), 500


if __name__ == "__main__":
    # use_reloader=False: evita que TensorFlow se cargue dos veces
    app.run(host="127.0.0.1", port=5000, debug=True, use_reloader=False)
