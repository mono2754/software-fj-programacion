# -*- coding: utf-8 -*-
"""
Software FJ - Clase Reserva.

Une un cliente, un servicio, una duración y un estado.
Estados posibles:  pendiente -> confirmada -> procesada
                   (y se puede cancelar mientras esté pendiente o confirmada)

Aquí se usan los bloques try/except, try/except/else/finally y el
encadenamiento de excepciones ("raise ... from ...").
"""

from entidad import Entidad
from cliente import Cliente
from servicio import Servicio, formato_pesos
from excepciones import (SoftwareFJError, DatosInvalidosError, OperacionNoPermitidaError,
                         ServicioNoDisponibleError, ReservaError)
from logger import registrar


class Reserva(Entidad):
    """Reserva de un servicio hecha por un cliente."""

    PREFIJO = "RES"     # los ids de las reservas serán RES-001, RES-002, ...

    def __init__(self, cliente, servicio, duracion):
        # 1) Validar que los objetos sean del tipo correcto.
        if not isinstance(cliente, Cliente):
            raise DatosInvalidosError("La reserva necesita un cliente válido.")
        if not isinstance(servicio, Servicio):
            raise DatosInvalidosError("La reserva necesita un servicio válido.")
        # 2) Validar que el servicio esté disponible.
        if not servicio.disponible:
            raise ServicioNoDisponibleError(f"El servicio '{servicio.nombre}' no está disponible.")
        # 3) Validar la duración. Si falla, se ENCADENA la excepción original con "from".
        try:
            servicio.validar_parametros(duracion)
        except DatosInvalidosError as error:
            raise ReservaError("No se pudo crear la reserva por una duración inválida.") from error
        super().__init__()                  # crea el id de la reserva
        self._cliente = cliente             # atributos privados
        self._servicio = servicio
        self._duracion = duracion
        self._estado = "pendiente"          # toda reserva empieza pendiente
        self._costo_final = None            # se calcula al procesarla

    # ----- propiedades de solo lectura -----
    @property
    def estado(self):
        return self._estado

    @property
    def cliente(self):
        return self._cliente

    @property
    def servicio(self):
        return self._servicio

    @property
    def costo_final(self):
        return self._costo_final

    # ----- operaciones de la reserva -----
    def confirmar(self):
        """Confirma la reserva (solo si está pendiente)."""
        if self._estado != "pendiente":
            raise OperacionNoPermitidaError(
                f"No se puede confirmar la reserva {self.id}: está {self._estado}."
            )
        self._estado = "confirmada"
        registrar("INFO", f"Reserva {self.id} confirmada.")

    def cancelar(self):
        """Cancela la reserva (solo si está pendiente o confirmada)."""
        if self._estado not in ("pendiente", "confirmada"):
            raise OperacionNoPermitidaError(
                f"No se puede cancelar la reserva {self.id}: está {self._estado}."
            )
        self._estado = "cancelada"
        registrar("INFO", f"Reserva {self.id} cancelada.")

    def procesar(self, impuesto=None, descuento=None):
        """
        Procesa la reserva: calcula el costo final.
        Usa try/except/else/finally:
            try     -> intenta hacer el cálculo
            except  -> si falla, encadena el error original en un ReservaError
            else    -> se ejecuta SOLO si no hubo error
            finally -> se ejecuta SIEMPRE (haya o no error)
        """
        try:
            if self._estado != "confirmada":
                raise OperacionNoPermitidaError(
                    f"La reserva {self.id} debe estar confirmada para procesarse (está {self._estado})."
                )
            costo = self._servicio.calcular_costo_total(self._duracion, impuesto, descuento)
        except SoftwareFJError as error:
            # "from error" guarda la causa original (encadenamiento de excepciones).
            raise ReservaError(f"No se pudo procesar la reserva {self.id}.") from error
        else:
            self._costo_final = costo
            self._estado = "procesada"
            registrar("INFO", f"Reserva {self.id} procesada. Costo final: {formato_pesos(costo)}.")
            return costo
        finally:
            registrar("INFO", f"Fin del intento de procesar la reserva {self.id}.")

    # ----- método obligatorio de la clase abstracta -----
    def descripcion(self):
        costo = formato_pesos(self._costo_final) if self._costo_final is not None else "sin calcular"
        return (f"Reserva {self.id} | {self._cliente.nombre} | {self._servicio.nombre} | "
                f"duración {self._duracion} | estado {self._estado} | costo {costo}")

    def __str__(self):
        return self.descripcion()
