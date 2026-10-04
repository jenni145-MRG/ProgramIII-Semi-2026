from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse
import json

import crud_empleados

port = 3001

class miServidor(SimpleHTTPRequestHandler):
    def responder(self, datos, codigo=200):
        cuerpo = json.dumps(datos, default=str).encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def do_POST(self):
        try:
            longitud = int(self.headers['Content-Length'])
            datos = json.loads(self.rfile.read(longitud).decode("utf-8"))
            ruta = urlparse(self.path).path

            if ruta == "/registro":
                respuesta = crud_empleados.registrar_empleado(datos)
            elif ruta == "/login":
                respuesta = crud_empleados.iniciar_sesion(datos)
            else:
                return self.responder({'ok': False, 'msg': 'Ruta no encontrada'}, 404)

            self.responder(respuesta)

        except Exception as e:
            self.responder({'ok': False, 'msg': f'Error del servidor: {e}'}, 500)

    def do_GET(self):
        urlParse = urlparse(self.path)

        try:
            if urlParse.path == "/":
                self.path = "/inicio.html"
                return SimpleHTTPRequestHandler.do_GET(self)
            else:
                return SimpleHTTPRequestHandler.do_GET(self)

        except Exception as e:
            self.responder({'ok': False, 'msg': f'Error del servidor: {e}'}, 500)


if __name__ == "__main__":
    print(f"Servidor corriendo en el puerto {port} -> http://localhost:{port}")
    server = HTTPServer(("localhost", port), miServidor)
    server.serve_forever()