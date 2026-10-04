import mysql.connector
from mysql.connector import Error

class Conexion:
    def __init__(self):
        self.host = "localhost"
        self.port = 3306
        self.user = "root"
        self.password = ""
        self.database = "ferregestion_db"
        self.conexion = None

        try:
            self.conexion = mysql.connector.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                database=self.database,
                autocommit=True
            )
        except Error as e:
            print(f"Error: {e}")

    def _asegurar_conexion(self):
        if self.conexion is None or not self.conexion.is_connected():
            self.conexion = mysql.connector.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                database=self.database,
                autocommit=True
            )
        else:
            self.conexion.ping(reconnect=True, attempts=3, delay=1)

    def consultar(self, sql, params=None):
        try:
            self._asegurar_conexion()
            cursor = self.conexion.cursor(dictionary=True)
            cursor.execute(sql, params)
            filas = cursor.fetchall()
            cursor.close()
            return filas
        except Error as e:
            return None

    def ejecutar(self, sql, datos):
        try:
            self._asegurar_conexion()
            cursor = self.conexion.cursor()
            cursor.execute(sql, datos)
            self.conexion.commit()
            cursor.close()
            return 'ok'
        except Error as e:
            return f'Error: {e}'

    def ejecutar_transaccion(self, operaciones):
        try:
            self._asegurar_conexion()
            self.conexion.start_transaction()
            cursor = self.conexion.cursor()
            for sql, datos in operaciones:
                cursor.execute(sql, datos)
            self.conexion.commit()
            cursor.close()
            return 'ok'
        except Error as e:
            try:
                self.conexion.rollback()
            except Error:
                pass
            return f'Error: {e}'