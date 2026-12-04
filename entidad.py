# -*- coding: utf-8 -*-
"""
Software FJ - Clase abstracta Entidad.

Representa cualquier "cosa" general del sistema (cliente, servicio, reserva).
Al ser abstracta, NO se pueden crear objetos directamente de ella: solo
sirve de molde para las demás clases.
"""

from abc import ABC, abstractmethod   # herramientas para crear clases abstractas


class Entidad(ABC):
    """Clase abstracta base: da un identificador único a cada objeto."""

    PREFIJO = "ENT"     # cada clase hija cambia este prefijo (CLI, SRV, RES)
    _contadores = {}    # atributo de clase: lleva un contador por cada prefijo

    def __init__(self):
        # Suma 1 al contador de este tipo de entidad (si no existe, empieza en 0).
        numero = Entidad._contadores.get(self.PREFIJO, 0) + 1
        Entidad._contadores[self.PREFIJO] = numero
        self._id = f"{self.PREFIJO}-{numero:03d}"     # ejemplo: CLI-001

    @property
    def id(self):
        """Retorna el identificador (solo lectura)."""
        return self._id

    @abstractmethod
    def descripcion(self):
        """Cada clase hija debe explicar cómo se describe a sí misma."""
        pass
