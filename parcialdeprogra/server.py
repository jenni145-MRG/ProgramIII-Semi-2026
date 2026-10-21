# Servidor HTTP Principal - Estudiante: usss019125
import json
import os
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

# Garantiza que las rutas relativas (index.html, vistas/) funcionen sin importar desde donde se ejecute
os.chdir(os.path.dirname(os.path.abspath(__file__)))

import crud_usuarios_usss019125

PORT = 3004
VISTAS_PERMITIDAS = {'login', 'usuarios', 'busqueda_usuarios'}
crudUsuarios = crud_usuarios_usss019125.crud_usuarios_usss019125()


class ServidorUnico(ThreadingHTTPServer):
    # En Windows, allow_reuse_address=True deja abrir varios servidores en el mismo puerto sin avisar
    allow_reuse_address = False
    daemon_threads = True  # una conexion vacia del navegador ya no bloquea a las demas


class miServidor(SimpleHTTPRequestHandler):
    def end_headers(self):
        # Evita que el navegador use versiones viejas de app.js / vistas
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def _responder_json(self, codigo, contenido):
        cuerpo = json.dumps(contenido).encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def do_POST(self):
        try:
            longitud = int(self.headers.get('Content-Length', 0))
            raw_datos = self.rfile.read(longitud).decode("utf-8")
            datos = json.loads(raw_datos)  # JSON enviado por jQuery

            modulo = datos.get("modulo")
            respuesta = {'msg': 'Módulo desconocido'}

            if modulo == "usuarios":
                respuesta = {'msg': crudUsuarios.administrar(datos)}
            elif modulo == "login":
                respuesta = crudUsuarios.validar_login(datos.get("usuario"), datos.get("clave"))

            self._responder_json(200, respuesta)
        except Exception as e:
            self._responder_json(500, {'msg': f'Error interno: {str(e)}'})

    def do_GET(self):
        urlParse = urlparse(self.path)
        qs = parse_qs(urlParse.query)
        path = urlParse.path

        if path == "/vistas":
            form = qs.get('form', [''])[0]
            file_path = os.path.join("vistas", f"{form}.html")
            if form in VISTAS_PERMITIDAS and os.path.exists(file_path):
                with open(file_path, "r", encoding="utf-8") as f:
                    contenido = f.read().encode("utf-8")
                self.send_response(200)
                self.send_header("Content-type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(contenido)))
                self.end_headers()
                self.wfile.write(contenido)
            else:
                self.send_error(404, "Vista no encontrada")

        elif path == "/usuarios":
            buscar = qs.get('buscar', [''])[0]
            datos = crudUsuarios.consultar(buscar)
            if datos is None:
                self._responder_json(500, {'msg': 'Error al consultar la base de datos'})
            else:
                self._responder_json(200, datos)

        elif path.lower().endswith(('.py', '.sql', '.pyc')):
            # No exponer el codigo del servidor ni la base de datos
            self.send_error(404, "No encontrado")
        else:
            super().do_GET()


if __name__ == "__main__":
    print(f"Servidor corriendo en http://localhost:{PORT} [usss019125]")
    try:
        server = ServidorUnico(("localhost", PORT), miServidor)
    except OSError:
        print(f"ERROR: el puerto {PORT} ya está en uso. Cierre el otro servidor (netstat -ano | findstr :{PORT}).")
        raise SystemExit(1)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido")
    finally:
        server.server_close()
