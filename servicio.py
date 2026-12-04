# -*- coding: utf-8 -*-
"""
Software FJ - Clase abstracta Servicio y tres servicios especializados.

    Servicio (abstracta)
      |-- ReservaSala             (se cobra por hora)
      |-- AlquilerEquipo          (se cobra por día)
      |-- AsesoriaEspecializada   (se cobra por hora, con recargo si es senior)

Conceptos: abstracción, herencia, polimorfismo (métodos sobrescritos) y
sobrecarga de métodos (calcular_costo_total con parámetros opcionales).
"""

from abc import abstractmethod
from entidad import Entidad
from excepciones import DatosInvalidosError, CalculoInconsistenteError


def es_numero(valor):
    """True si el valor es un número (int o float). Los booleanos no cuentan."""
    return isinstance(valor, (int, float)) and not isinstance(valor, bool)


def formato_pesos(valor):
    """Convierte 142800 en '$142.800' para mostrarlo al usuario."""
    return "$" + f"{valor:,.0f}".replace(",", ".")


# =============================================================================
# CLASE ABSTRACTA Servicio
# =============================================================================
class Servicio(Entidad):
    """Clase abstracta: define lo que todo servicio debe tener y hacer."""

    PREFIJO = "SRV"     # los ids de los servicios serán SRV-001, SRV-002, ...

    def __init__(self, nombre, tarifa_base, disponible=True):
        # Validaciones de los datos comunes a todos los servicios.
        if not isinstance(nombre, str) or len(nombre.strip()) < 3:
            raise DatosInvalidosError("El nombre del servicio debe tener al menos 3 caracteres.")
        if not es_numero(tarifa_base) or tarifa_base <= 0:
            raise DatosInvalidosError(f"La tarifa '{tarifa_base}' debe ser un número mayor que cero.")
        super().__init__()                  # crea el id (solo si todo fue válido)
        self._nombre = nombre.strip()       # atributos privados (encapsulación)
        self._tarifa_base = tarifa_base
        self._disponible = disponible

    # ----- propiedades de solo lectura -----
    @property
    def nombre(self):
        return self._nombre

    @property
    def tarifa_base(self):
        return self._tarifa_base

    @property
    def disponible(self):
        return self._disponible

    def marcar_disponible(self, valor):
        """Cambia si el servicio está disponible (True) o no (False)."""
        self._disponible = bool(valor)

    # ----- métodos abstractos: cada servicio los implementa a su manera -----
    @abstractmethod
    def validar_parametros(self, duracion):
        """Revisa que la duración sea válida para este tipo de servicio."""
        pass

    @abstractmethod
    def calcular_costo(self, duracion):
        """Calcula el costo base (sin impuestos ni descuentos)."""
        pass

    @abstractmethod
    def describir(self):
        """Retorna un texto que describe el servicio."""
        pass

    def descripcion(self):
        """Método exigido por Entidad: reutiliza describir()."""
        return f"{self.id} | {self.describir()}"

    def __str__(self):
        return self.descripcion()

    # ----- método "sobrecargado" -----
    def calcular_costo_total(self, duracion, impuesto=None, descuento=None):
        """
        Python no tiene sobrecarga como Java, pero se simula con parámetros
        opcionales. Este método se puede llamar de varias formas:
            calcular_costo_total(3)                  -> costo base
            calcular_costo_total(3, 0.19)            -> con impuesto
            calcular_costo_total(3, 0.19, 0.10)      -> con impuesto y descuento
            calcular_costo_total(3, descuento=0.10)  -> solo con descuento
        impuesto y descuento se escriben como fracciones (0.19 = 19 %).
        """
        self.validar_parametros(duracion)           # revisa la duración
        costo = self.calcular_costo(duracion)       # polimorfismo: cada hija calcula distinto
        if descuento is not None:                   # variante con descuento
            if not es_numero(descuento) or not (0 <= descuento <= 1):
                raise CalculoInconsistenteError(
                    f"El descuento {descuento} no es válido (debe estar entre 0 y 1)."
                )
            costo = costo - costo * descuento
        if impuesto is not None:                    # variante con impuesto
            if not es_numero(impuesto) or not (0 <= impuesto <= 1):
                raise CalculoInconsistenteError(
                    f"El impuesto {impuesto} no es válido (debe estar entre 0 y 1)."
                )
            costo = costo + costo * impuesto
        if costo <= 0:                              # un costo final nunca puede ser 0 o negativo
            raise CalculoInconsistenteError("El costo final debe ser mayor que cero.")
        return round(costo, 2)


# =============================================================================
# SERVICIO 1: Reserva de salas (por hora)
# =============================================================================
class ReservaSala(Servicio):
    """Sala de reuniones que se reserva por horas (máximo 8)."""

    def __init__(self, nombre, tarifa_hora, capacidad):
        # Se valida lo propio de la sala antes de llamar al padre.
        if not isinstance(capacidad, int) or isinstance(capacidad, bool) or capacidad <= 0:
            raise DatosInvalidosError("La capacidad de la sala debe ser un entero mayor que cero.")
        super().__init__(nombre, tarifa_hora)
        self._capacidad = capacidad

    def validar_parametros(self, duracion):
        # La duración (en horas) debe ser un número entre 0 y 8.
        if not es_numero(duracion) or not (0 < duracion <= 8):
            raise DatosInvalidosError(f"Duración inválida ({duracion}): la sala se reserva entre 0 y 8 horas.")

    def calcular_costo(self, duracion):
        return duracion * self._tarifa_base         # horas x tarifa por hora

    def describir(self):
        return (f"Sala '{self._nombre}' | capacidad {self._capacidad} personas | "
                f"{formato_pesos(self._tarifa_base)} por hora")


# =============================================================================
# SERVICIO 2: Alquiler de equipos (por día)
# =============================================================================
class AlquilerEquipo(Servicio):
    """Equipo que se alquila por días (máximo 30) con un cargo de entrega."""

    def __init__(self, nombre, tarifa_dia, equipo, cargo_entrega=0):
        if not isinstance(equipo, str) or len(equipo.strip()) < 3:
            raise DatosInvalidosError("Debe indicar el nombre del equipo (mínimo 3 caracteres).")
        if not es_numero(cargo_entrega) or cargo_entrega < 0:
            raise DatosInvalidosError("El cargo de entrega no puede ser negativo.")
        super().__init__(nombre, tarifa_dia)
        self._equipo = equipo.strip()
        self._cargo_entrega = cargo_entrega

    def validar_parametros(self, duracion):
        # La duración (en días) debe ser un número entre 0 y 30.
        if not es_numero(duracion) or not (0 < duracion <= 30):
            raise DatosInvalidosError(f"Duración inválida ({duracion}): el alquiler es de 1 a 30 días.")

    def calcular_costo(self, duracion):
        return duracion * self._tarifa_base + self._cargo_entrega   # días x tarifa + entrega

    def describir(self):
        return (f"Alquiler '{self._nombre}' ({self._equipo}) | "
                f"{formato_pesos(self._tarifa_base)} por día + entrega {formato_pesos(self._cargo_entrega)}")


# =============================================================================
# SERVICIO 3: Asesoría especializada (por hora)
# =============================================================================
class AsesoriaEspecializada(Servicio):
    """Asesoría por horas (máximo 6). El nivel senior cuesta 30 % más."""

    NIVELES = ["junior", "senior"]

    def __init__(self, nombre, tarifa_hora, especialidad, nivel="junior"):
        if not isinstance(especialidad, str) or len(especialidad.strip()) < 3:
            raise DatosInvalidosError("Debe indicar la especialidad de la asesoría.")
        if nivel not in self.NIVELES:
            raise DatosInvalidosError(f"Nivel '{nivel}' no válido. Opciones: {', '.join(self.NIVELES)}.")
        super().__init__(nombre, tarifa_hora)
        self._especialidad = especialidad.strip()
        self._nivel = nivel

    def validar_parametros(self, duracion):
        # La duración (en horas) debe ser un número entre 0 y 6.
        if not es_numero(duracion) or not (0 < duracion <= 6):
            raise DatosInvalidosError(f"Duración inválida ({duracion}): la asesoría dura entre 0 y 6 horas.")

    def calcular_costo(self, duracion):
        costo = duracion * self._tarifa_base        # horas x tarifa por hora
        if self._nivel == "senior":
            costo = costo * 1.30                    # recargo del 30 % para senior
        return costo

    def describir(self):
        return (f"Asesoría '{self._nombre}' de {self._especialidad} (nivel {self._nivel}) | "
                f"{formato_pesos(self._tarifa_base)} por hora")
