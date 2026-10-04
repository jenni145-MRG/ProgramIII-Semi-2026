import mysql.connector

class Conexion:
    def __init__(self):
        # Tus datos de conexión
        self.config = {
            'host': 'localhost',
            'user': 'root',
            'password': '',  # tu contraseña de mysql
            'database': 'campesinostock' # tu base de datos
        }

    def conectar(self):
        return mysql.connector.connect(**self.config)

    def ejecutar(self, sql, valores):
        try:
            con = self.conectar()
            cursor = con.cursor()
            cursor.execute(sql, valores)
            con.commit()  # <-- ¡ESTO ES LO QUE GUARDA LOS CAMBIOS EN LA BD!
            cursor.close()
            con.close()
            return 'ok'
        except Exception as e:
            print(f"Error al ejecutar SQL: {e}")
            return str(e)

    def consultar(self, sql, valores=()):
        try:
            con = self.conectar()
            cursor = con.cursor(dictionary=True) # dictionary=True para poder usar empleado['id_empleado']
            cursor.execute(sql, valores)
            resultado = cursor.fetchall()
            cursor.close()
            con.close()
            return resultado
        except Exception as e:
            print(f"Error al consultar SQL: {e}")
            return []