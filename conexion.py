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
        print("Conectando a la base de datos...")


        try:
            self.conexion = mysql.connector.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                database=self.database,
                autocommit=True
            )
            if self.conexion.is_connected():
                print("Conexion exitosa")
            else:
                print("No se pudo conectar a la base de datos")
        except Error as e:
            print(f"Error al conectar a la base de datos: {e}")

    def _asegurar_conexion(self):
        """Reconecta si MySQL cerró la conexión por inactividad."""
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
            print(f"Error al consultar la base de datos: {e}")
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
            print(f"Error al ejecutar la consulta: {e}")
            return f'Error: {e}'

    def ejecutar_transaccion(self, operaciones):
        """Ejecuta varias sentencias [(sql, datos), ...] como una sola unidad."""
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
            print(f"Error en la transaccion: {e}")
            try:
                self.conexion.rollback()
            except Error:
                pass
            return f'Error: {e}'       