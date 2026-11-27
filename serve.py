#!/usr/bin/env python3
"""Prueba local en un solo paso.

Uso:
    python serve.py

Reconstruye el sitio (build.py), lo sirve desde la carpeta dist/ y abre
el navegador. Ctrl+C para parar. No necesitas Go Live ni configurar nada.
"""
import functools
import http.server
import os
import socketserver
import subprocess
import sys
import webbrowser

PORT = 8000
HERE = os.path.dirname(os.path.abspath(__file__))

# 1) Reconstruir el sitio con el intérprete actual (el del venv si está activo).
subprocess.run([sys.executable, "build.py"], cwd=HERE, check=True)

# 2) Servir dist/ como raíz. Si el puerto está ocupado, prueba el siguiente.
os.chdir(HERE)
Handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory="dist")
socketserver.TCPServer.allow_reuse_address = True
httpd = None
for port in range(PORT, PORT + 20):
    try:
        httpd = socketserver.TCPServer(("", port), Handler)
        break
    except OSError:
        continue
if httpd is None:
    sys.exit("No hay ningún puerto libre entre {} y {}.".format(PORT, PORT + 19))

url = "http://localhost:{}".format(port)
print("\n  ➜  Sitio disponible en  {}   (Ctrl+C para parar)\n".format(url))
try:
    webbrowser.open(url)
except Exception:
    pass

with httpd:
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n  Servidor parado.")
