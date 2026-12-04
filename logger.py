# -*- coding: utf-8 -*-
"""
Software FJ - Registro de eventos y errores en un archivo de logs.

El archivo se guarda en la carpeta "logs" junto a este programa.
Es lo único que se escribe en archivo (el sistema no usa base de datos).
"""

import os                                  # para manejar carpetas y rutas
from datetime import datetime              # para escribir la fecha y la hora

# Ruta de la carpeta "logs" (junto a este archivo) y del archivo de eventos.
CARPETA_LOGS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")
ARCHIVO_LOG = os.path.join(CARPETA_LOGS, "eventos.log")


def registrar(nivel, mensaje):
    """Agrega una línea al log con fecha, nivel (INFO/ERROR) y mensaje."""
    try:
        os.makedirs(CARPETA_LOGS, exist_ok=True)         # crea la carpeta si no existe
        archivo = open(ARCHIVO_LOG, "a", encoding="utf-8")  # "a" = agregar al final
    except OSError as error:
        # Si no se puede escribir el log, el programa NO se detiene.
        print(f"[Aviso] No se pudo escribir en el log: {error}")
        return
    try:
        ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        archivo.write(f"{ahora} | {nivel} | {mensaje}\n")  # escribe la línea
    finally:
        archivo.close()                                    # siempre se cierra el archivo


def reiniciar_log():
    """Borra el contenido anterior del log (para que cada ejecución empiece limpia)."""
    try:
        os.makedirs(CARPETA_LOGS, exist_ok=True)
        with open(ARCHIVO_LOG, "w", encoding="utf-8"):     # "w" = vaciar el archivo
            pass
    except OSError as error:
        print(f"[Aviso] No se pudo reiniciar el log: {error}")


def leer_log():
    """Retorna el texto del log (o un aviso si todavía no existe)."""
    try:
        with open(ARCHIVO_LOG, "r", encoding="utf-8") as archivo:
            return archivo.read()
    except FileNotFoundError:
        return "(El archivo de log aún no existe)"
