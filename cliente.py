# -*- coding: utf-8 -*-
"""
Software FJ - Clase Cliente.

Guarda los datos personales con encapsulación: los atributos son privados
(empiezan con "_") y solo se cambian a través de propiedades que validan
el dato antes de guardarlo.
"""

from entidad import Entidad
from excepciones import DatosInvalidosError, ParametroFaltanteError


class Cliente(Entidad):
    """Cliente de Software FJ (nombre, correo y teléfono)."""

    PREFIJO = "CLI"     # los ids de los clientes serán CLI-001, CLI-002, ...

    def __init__(self, nombre=None, correo=None, telefono=None):
        # Si falta algún dato se lanza una excepción propia.
        if nombre is None or correo is None or telefono is None:
            raise ParametroFaltanteError(
                "Faltan datos obligatorios del cliente (nombre, correo y teléfono)."
            )
        # Estas asignaciones usan los "setters" de abajo, que validan cada dato.
        self.nombre = nombre
        self.correo = correo
        self.telefono = telefono
        # Solo si todo fue válido se crea el id (se llama al constructor del padre).
        super().__init__()

    # ----- nombre -----
    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, valor):
        # Debe ser texto con al menos 3 caracteres.
        if not isinstance(valor, str) or len(valor.strip()) < 3:
            raise DatosInvalidosError("El nombre debe ser un texto de al menos 3 caracteres.")
        # Solo se permiten letras y espacios (sin números ni símbolos).
        if not valor.replace(" ", "").isalpha():
            raise DatosInvalidosError(f"El nombre '{valor}' solo puede tener letras y espacios.")
        self._nombre = valor.strip()

    # ----- correo -----
    @property
    def correo(self):
        return self._correo

    @correo.setter
    def correo(self, valor):
        # Debe ser texto, sin espacios y con una sola "@".
        if not isinstance(valor, str) or " " in valor or valor.count("@") != 1:
            raise DatosInvalidosError(f"El correo '{valor}' no es válido.")
        usuario, dominio = valor.split("@")     # separa lo que está antes y después de "@"
        # El usuario no puede estar vacío y el dominio debe tener un punto (ej. correo.com).
        if usuario == "" or "." not in dominio or dominio.startswith(".") or dominio.endswith("."):
            raise DatosInvalidosError(f"El correo '{valor}' no es válido.")
        self._correo = valor.lower()

    # ----- teléfono -----
    @property
    def telefono(self):
        return self._telefono

    @telefono.setter
    def telefono(self, valor):
        # Debe ser texto con exactamente 10 dígitos (celular de Colombia).
        if not isinstance(valor, str) or not valor.isdigit() or len(valor) != 10:
            raise DatosInvalidosError(f"El teléfono '{valor}' debe tener 10 dígitos numéricos.")
        self._telefono = valor

    # ----- método obligatorio de la clase abstracta -----
    def descripcion(self):
        return f"Cliente {self.id}: {self._nombre} | {self._correo} | {self._telefono}"

    def __str__(self):
        return self.descripcion()
