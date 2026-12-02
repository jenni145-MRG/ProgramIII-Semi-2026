"""pepipto2.0 por separado (mismo resultado que entrenar_modelos.py)."""
import os
import numpy as np
import tensorflow as tf

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

celsius = np.array([-40, -10, 0, 8, 15, 22, 38, 100], dtype=float)
fahrenheit = np.array([-40, 14, 32, 46.4, 59, 71.6, 100.4, 212], dtype=float)

pepipto2_0 = tf.keras.Sequential(
    [tf.keras.layers.Input(shape=(1,)), tf.keras.layers.Dense(units=1)],
    name="pepipto2_0",
)
pepipto2_0.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=0.5), loss="mean_squared_error")
pepipto2_0.fit(celsius, fahrenheit, epochs=900, verbose=0)
print("¡Entrenamiento de pepipto2.0 completado!")

valor_c = 25.0
pred = pepipto2_0.predict(np.array([[valor_c]], dtype=float), verbose=0)[0][0]
print(f"{valor_c} °C -> {pred:.2f} °F")

peso, sesgo = pepipto2_0.layers[0].get_weights()
print(f"Peso (m): {peso[0][0]:.4f} | Sesgo (b): {sesgo[0]:.4f}")

# Mismo nombre de archivo que usa app.py
pepipto2_0.save(os.path.join(BASE_DIR, "pepipto2_0.keras"))
