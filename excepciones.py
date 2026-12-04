# -*- coding: utf-8 -*-
"""
Software FJ - Excepciones personalizadas.

Todas las excepciones del sistema heredan de SoftwareFJError. Así, en el
programa principal se pueden capturar todos los errores propios con un
solo "except SoftwareFJError".
"""


class SoftwareFJError(Exception):
    """Excepción base del sistema (de ella heredan todas las demás)."""
    pass


class DatosInvalidosError(SoftwareFJError):
    """Se usa cuando un dato tiene un valor o formato incorrecto."""
    pass


class ParametroFaltanteError(SoftwareFJError):
    """Se usa cuando falta un dato obligatorio."""
    pass


class OperacionNoPermitidaError(SoftwareFJError):
    """Se usa cuando se intenta una operación que no se puede hacer."""
    pass


class ServicioNoDisponibleError(SoftwareFJError):
    """Se usa cuando se quiere reservar un servicio no disponible."""
    pass


class ReservaError(SoftwareFJError):
    """Se usa cuando falla la creación o el procesamiento de una reserva."""
    pass


class CalculoInconsistenteError(SoftwareFJError):
    """Se usa cuando un cálculo de costos da un resultado incorrecto."""
    pass
