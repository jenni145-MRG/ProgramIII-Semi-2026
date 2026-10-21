import threading
import mysql.connector
from mysql.connector import Error


class Conexion:
    def __init__(self):
        self.host = "localhost"
        self.user = "root"
        self.password = ""
        self.database = "db_academica"
        self.conexion = None
        self._lock = threading.RLock()  # la conexion MySQL no es segura entre hilos
        print("Conectando a la base de datos...")
        self._conectar()

    def _conectar(self):
        try:
            self.conexion = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
                charset="utf8mb4",
                autocommit=True
            )
            if self.conexion.is_connected():
                print("Conexion exitosa")
            else:
                print("No se pudo conectar a la base de datos")
        except Error as e:
            self.conexion = None
            print(f"Error al conectar a la base de datos: {e}")

    def _asegurar_conexion(self):
        # Reconecta si la conexion no existe o se cerro por inactividad
        if self.conexion is None or not self.conexion.is_connected():
            self._conectar()
        return self.conexion is not None and self.conexion.is_connected()

    def consultar(self, sql, params=None):
        with self._lock:
            return self._consultar(sql, params)

    def _consultar(self, sql, params=None):
        cursor = None
        try:
            if not self._asegurar_conexion():
                return None
            cursor = self.conexion.cursor(dictionary=True)
            cursor.execute(sql, params or ())
            return cursor.fetchall()
        except Error as e:
            print(f"Error al consultar la base de datos: {e}")
            return None
        finally:
            if cursor is not None:
                cursor.close()

    def ejecutar(self, sql, datos):
        with self._lock:
            return self._ejecutar(sql, datos)

    def _ejecutar(self, sql, datos):
        cursor = None
        try:
            if not self._asegurar_conexion():
                return "Error: no hay conexion con la base de datos"
            cursor = self.conexion.cursor()
            cursor.execute(sql, datos)
            self.conexion.commit()
            return 'ok'
        except Error as e:
            print(f"Error al ejecutar la consulta: {e}")
            if getattr(e, "errno", None) == 1062:
                return "El usuario ya existe, use otro nombre de usuario"
            return f"Error: {e}"
        finally:
            if cursor is not None:
                cursor.close()
