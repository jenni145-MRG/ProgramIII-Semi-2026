"""Entrena y guarda los dos modelos (pepito y pepipto2.0).

Uso:  python entrenar_modelos.py
(app.py también lo ejecuta solo si faltan los archivos .keras)
"""
import os
import numpy as np
import tensorflow as tf

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Nombre público -> archivo (sin puntos en el nombre del archivo ni del modelo)
MODEL_FILES = {
    "pepito": os.path.join(BASE_DIR, "pepito.keras"),
    "pepipto2.0": os.path.join(BASE_DIR, "pepipto2_0.keras"),
}

# Datos (Celsius -> Fahrenheit)
celsius_base = np.array([0, 10, 20, 30, 100], dtype=float)
fahrenheit_base = np.array([32, 50, 68, 86, 212], dtype=float)

celsius_completo = np.array([-40, -10, 0, 8, 15, 22, 38, 100], dtype=float)
fahrenheit_completo = np.array([-40, 14, 32, 46.4, 59, 71.6, 100.4, 212], dtype=float)


def crear_y_entrenar(nombre, x, y, epochs, lr):
    tf.keras.utils.set_random_seed(42)  # resultados repetibles
    modelo = tf.keras.Sequential([
        tf.keras.layers.Input(shape=(1,)),
        tf.keras.layers.Dense(units=1),
    ], name=nombre)
    modelo.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=lr),
        loss="mean_squared_error",
    )
    modelo.fit(x, y, epochs=epochs, verbose=0)
    peso, sesgo = modelo.layers[0].get_weights()
    print(f"[{nombre}] Entrenado -> Peso: {peso[0][0]:.4f} | Sesgo: {sesgo[0]:.4f}")
    return modelo


def entrenar_todos():
    pepito = crear_y_entrenar("pepito", celsius_base, fahrenheit_base, epochs=250, lr=0.3)
    pepito.save(MODEL_FILES["pepito"])

    pepipto = crear_y_entrenar("pepipto2_0", celsius_completo, fahrenheit_completo, epochs=900, lr=0.5)
    pepipto.save(MODEL_FILES["pepipto2.0"])
    print("\nModelos guardados en:", BASE_DIR)


if __name__ == "__main__":
    entrenar_todos()
