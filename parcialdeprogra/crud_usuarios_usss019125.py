import conexion

db = conexion.Conexion()

TABLA = "usuarios_usss019125"
COLUMNAS = "idUsuario, usuario, nombre, direccion, telefono"  # nunca se envia la clave al navegador


class crud_usuarios_usss019125:
    def consultar(self, buscar=''):
        sql = (f"SELECT {COLUMNAS} FROM {TABLA} "
               "WHERE nombre LIKE %s OR usuario LIKE %s ORDER BY idUsuario")
        param = f"%{buscar}%"
        return db.consultar(sql, (param, param))

    def validar_login(self, usuario, clave):
        if not usuario or not clave:
            return {'status': 'error', 'msg': 'Ingrese usuario y clave'}
        # Se aplica MD5 a la clave ingresada para que coincida con la base de datos
        sql = f"SELECT {COLUMNAS} FROM {TABLA} WHERE usuario = %s AND clave = MD5(%s)"
        resultado = db.consultar(sql, (usuario, clave))
        if resultado is None:
            return {'status': 'error', 'msg': 'No hay conexion con la base de datos'}
        if len(resultado) > 0:
            return {'status': 'ok', 'usuario': resultado[0]}
        return {'status': 'error', 'msg': 'Credenciales incorrectas'}

    def _texto(self, datos, campo):
        valor = datos.get(campo)
        return str(valor).strip() if valor is not None else ''

    def administrar(self, datos):
        try:
            accion = datos.get('accion')

            if accion == 'eliminar':
                id_usuario = self._texto(datos, 'idUsuario')
                if not id_usuario.isdigit():
                    return "Identificador de usuario no valido"
                return db.ejecutar(f"DELETE FROM {TABLA} WHERE idUsuario=%s", (int(id_usuario),))

            if accion not in ('nuevo', 'modificar'):
                return "Acción no válida"

            usuario = self._texto(datos, 'usuario')
            clave = self._texto(datos, 'clave')
            nombre = self._texto(datos, 'nombre')
            direccion = self._texto(datos, 'direccion')
            telefono = self._texto(datos, 'telefono')

            if not (usuario and nombre and direccion and telefono):
                return "Complete todos los campos obligatorios"
            if len(usuario) > 35 or len(nombre) > 85 or len(direccion) > 100 or len(telefono) > 9:
                return "Algún campo excede la longitud permitida"

            if accion == 'nuevo':
                if not clave:
                    return "La clave es obligatoria"
                sql = (f"INSERT INTO {TABLA}(usuario, clave, nombre, direccion, telefono) "
                       "VALUES(%s, MD5(%s), %s, %s, %s)")
                valores = (usuario, clave, nombre, direccion, telefono)
            else:
                id_usuario = self._texto(datos, 'idUsuario')
                if not id_usuario.isdigit():
                    return "Identificador de usuario no valido"
                if clave:
                    sql = (f"UPDATE {TABLA} SET usuario=%s, clave=MD5(%s), nombre=%s, direccion=%s, telefono=%s "
                           "WHERE idUsuario=%s")
                    valores = (usuario, clave, nombre, direccion, telefono, int(id_usuario))
                else:
                    # Clave vacia = se conserva la clave actual (evita volver a aplicar MD5 sobre un hash)
                    sql = (f"UPDATE {TABLA} SET usuario=%s, nombre=%s, direccion=%s, telefono=%s "
                           "WHERE idUsuario=%s")
                    valores = (usuario, nombre, direccion, telefono, int(id_usuario))

            return db.ejecutar(sql, valores)
        except Exception as e:
            return f"Error al procesar usuario: {e}"
