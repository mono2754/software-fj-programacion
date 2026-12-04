# -*- coding: utf-8 -*-
"""
Software FJ - Clase SistemaFJ.

Administra las listas internas de clientes, servicios y reservas.
No se usa base de datos: todo vive en listas dentro del programa.
"""

from cliente import Cliente
from servicio import Servicio
from reserva import Reserva
from excepciones import DatosInvalidosError, OperacionNoPermitidaError
from logger import registrar


class SistemaFJ:
    """Sistema integral de gestión de clientes, servicios y reservas."""

    def __init__(self):
        self._clientes = []         # lista interna de clientes
        self._servicios = []        # lista interna de servicios
        self._reservas = []         # lista interna de reservas

    def registrar_cliente(self, cliente):
        """Agrega un cliente a la lista (no se permiten correos repetidos)."""
        if not isinstance(cliente, Cliente):
            raise DatosInvalidosError("Solo se pueden registrar objetos de tipo Cliente.")
        for existente in self._clientes:
            if existente.correo == cliente.correo:
                raise OperacionNoPermitidaError(
                    f"Ya existe un cliente registrado con el correo {cliente.correo}."
                )
        self._clientes.append(cliente)
        registrar("INFO", f"Cliente registrado: {cliente.descripcion()}")
        return cliente

    def registrar_servicio(self, servicio):
        """Agrega un servicio a la lista."""
        if not isinstance(servicio, Servicio):
            raise DatosInvalidosError("Solo se pueden registrar objetos de tipo Servicio.")
        self._servicios.append(servicio)
        registrar("INFO", f"Servicio registrado: {servicio.descripcion()}")
        return servicio

    def crear_reserva(self, cliente, servicio, duracion):
        """Crea una reserva (el cliente y el servicio deben estar registrados)."""
        if cliente not in self._clientes:
            raise OperacionNoPermitidaError("El cliente no está registrado en el sistema.")
        if servicio not in self._servicios:
            raise OperacionNoPermitidaError("El servicio no está registrado en el sistema.")
        reserva = Reserva(cliente, servicio, duracion)   # puede lanzar excepciones
        self._reservas.append(reserva)
        registrar("INFO", f"Reserva creada: {reserva.descripcion()}")
        return reserva

    # ----- consultas -----
    def listar_clientes(self):
        return list(self._clientes)         # retorna una copia para proteger la lista original

    def listar_servicios(self):
        return list(self._servicios)

    def listar_reservas(self):
        return list(self._reservas)
