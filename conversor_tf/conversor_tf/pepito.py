"""Versión del curso (Colab) corregida: lee conversor.csv local y funciona en VS Code."""
import os
import numpy as np
import pandas as pd
import tensorflow as tf

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ruta_csv = os.path.join(BASE_DIR, "conversor.csv")

# Leer datos (si no existe el CSV, usa datos propios para que siempre funcione)
if os.path.exists(ruta_csv):
    datos = pd.read_csv(ruta_csv, sep=";", encoding="utf-8")
    datos.columns = [c.strip().lower() for c in datos.columns]
    c = datos["celsius"].astype(float)
    # acepta "farenheit" o "fahrenheit"
    col_f = "fahrenheit" if "fahrenheit" in datos.columns else "farenheit"
    f = datos[col_f].astype(float)
else:
    print("No se encontró conversor.csv, usando datos de ejemplo.")
    c = pd.Series([0, 10, 20, 30, 100], dtype=float)
    f = c * 1.8 + 32
print(c.tolist(), f.tolist())

# Crear modelo
pepito = tf.keras.Sequential([
    tf.keras.layers.Input(shape=(1,)),
    tf.keras.layers.Dense(units=1),
])

# Compilar
pepito.compile(optimizer=tf.keras.optimizers.Adam(0.3), loss="mean_squared_error")

# Entrenar
pepito.fit(c.values, f.values, epochs=250, verbose=0)

# Probar y guardar
resp = pepito.predict(np.array([[100.0]]), verbose=0)
print("100 °C ->", resp[0][0], "°F")
pepito.save(os.path.join(BASE_DIR, "pepito.keras"))
