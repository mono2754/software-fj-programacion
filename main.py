# -*- coding: utf-8 -*-
"""
Software FJ - Programa principal.

Simula 18 operaciones completas (válidas e inválidas) para demostrar que el
sistema sigue funcionando aunque ocurran errores. Cada operación se ejecuta
dentro de la función ejecutar_operacion(), que captura las excepciones,
las registra en el archivo de logs y deja que el programa continúe.

Para ejecutarlo:   python main.py
"""

from datetime import datetime
from cliente import Cliente
from servicio import ReservaSala, AlquilerEquipo, AsesoriaEspecializada, formato_pesos
from sistema import SistemaFJ
from excepciones import SoftwareFJError
from logger import registrar, reiniciar_log, leer_log, ARCHIVO_LOG

contador_operaciones = 0   # lleva la cuenta de las operaciones simuladas


def ejecutar_operacion(descripcion, funcion):
    """
    Ejecuta una operación de forma segura.
    - Si todo sale bien, la registra como INFO (bloque else).
    - Si falla, registra el ERROR y el programa SIGUE (bloques except).
    Retorna el resultado de la operación, o None si falló.
    """
    global contador_operaciones
    contador_operaciones += 1
    print(f"\n[{contador_operaciones:02d}] {descripcion}")
    try:
        resultado = funcion()                       # intenta hacer la operación
    except SoftwareFJError as error:                # errores propios del sistema
        causa = f" | causa original: {error.__cause__}" if error.__cause__ else ""
        print(f"     ERROR CONTROLADO ({type(error).__name__}): {error}{causa}")
        registrar("ERROR", f"Operación {contador_operaciones:02d} - {descripcion} - "
                           f"{type(error).__name__}: {error}{causa}")
        return None
    except Exception as error:                      # cualquier otro error inesperado
        print(f"     ERROR INESPERADO ({type(error).__name__}): {error}")
        registrar("ERROR", f"Operación {contador_operaciones:02d} - {descripcion} - "
                           f"ERROR INESPERADO {type(error).__name__}: {error}")
        return None
    else:                                           # solo si NO hubo error
        print(f"     OK -> {resultado}")
        registrar("INFO", f"Operación {contador_operaciones:02d} exitosa - {descripcion}")
        return resultado


def flujo_reserva(sistema, cliente, servicio, duracion, impuesto=None, descuento=None, confirmar=True):
    """Operación completa: crear la reserva, confirmarla y procesarla (calcular el costo)."""
    reserva = sistema.crear_reserva(cliente, servicio, duracion)
    if confirmar:
        reserva.confirmar()
    reserva.procesar(impuesto, descuento)
    return reserva


def reservar_servicio_no_disponible(sistema, cliente, servicio):
    """Marca un servicio como no disponible, intenta reservarlo y luego lo deja disponible otra vez."""
    servicio.marcar_disponible(False)
    try:
        return sistema.crear_reserva(cliente, servicio, 2)
    finally:
        servicio.marcar_disponible(True)           # siempre se restablece


def crear_y_cancelar_dos_veces(sistema, cliente, servicio):
    """Crea una reserva, la cancela y vuelve a intentar cancelarla (esto debe fallar)."""
    reserva = sistema.crear_reserva(cliente, servicio, 1)
    reserva.cancelar()
    reserva.cancelar()
    return reserva


def main():
    ahora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    print("=" * 62)
    print(" SOFTWARE FJ - GESTIÓN DE CLIENTES, SERVICIOS Y RESERVAS")
    print(f" Fecha y hora de ejecución: {ahora}")
    print("=" * 62)

    reiniciar_log()                                  # empieza con el log vacío
    registrar("INFO", "Inicio de la simulación de Software FJ.")
    sistema = SistemaFJ()

    # ---------------- CLIENTES (5 operaciones) ----------------
    print("\n--- CLIENTES ---")
    ana = ejecutar_operacion(
        "Registrar cliente válido (Ana Gómez)",
        lambda: sistema.registrar_cliente(Cliente("Ana Gómez", "ana.gomez@correo.com", "3001234567")))
    carlos = ejecutar_operacion(
        "Registrar cliente válido (Carlos Ruiz)",
        lambda: sistema.registrar_cliente(Cliente("Carlos Ruiz", "carlos.ruiz@correo.com", "3109876543")))
    ejecutar_operacion(
        "Registrar cliente con correo inválido",
        lambda: sistema.registrar_cliente(Cliente("Laura Pérez", "laura.correo.com", "3201112233")))
    ejecutar_operacion(
        "Registrar cliente sin datos (parámetros faltantes)",
        lambda: sistema.registrar_cliente(Cliente()))
    ejecutar_operacion(
        "Registrar cliente con correo repetido",
        lambda: sistema.registrar_cliente(Cliente("Ana María Gómez", "ana.gomez@correo.com", "3001234567")))

    # ---------------- SERVICIOS (4 operaciones) ----------------
    print("\n--- SERVICIOS ---")
    sala = ejecutar_operacion(
        "Crear servicio de sala válido",
        lambda: sistema.registrar_servicio(ReservaSala("Sala Innovación", 40000, 10)))
    equipo = ejecutar_operacion(
        "Crear servicio de alquiler de equipo válido",
        lambda: sistema.registrar_servicio(AlquilerEquipo("Portátil Pro", 25000, "Portátil", 8000)))
    asesoria = ejecutar_operacion(
        "Crear servicio de asesoría válido",
        lambda: sistema.registrar_servicio(
            AsesoriaEspecializada("Asesoría en Python", 60000, "Programación", "senior")))
    ejecutar_operacion(
        "Crear servicio con tarifa negativa",
        lambda: sistema.registrar_servicio(ReservaSala("Sala Falsa", -5000, 4)))

    # ---------------- RESERVAS (8 operaciones) ----------------
    print("\n--- RESERVAS ---")
    ejecutar_operacion(
        "Reserva completa: Ana reserva la sala 3 horas (con IVA 19 %)",
        lambda: flujo_reserva(sistema, ana, sala, 3, impuesto=0.19))
    ejecutar_operacion(
        "Reserva completa: Carlos reserva asesoría 2 horas (IVA 19 % y descuento 10 %)",
        lambda: flujo_reserva(sistema, carlos, asesoria, 2, impuesto=0.19, descuento=0.10))
    ejecutar_operacion(
        "Reserva de equipo 5 días sin impuesto ni descuento (costo base)",
        lambda: flujo_reserva(sistema, ana, equipo, 5))
    ejecutar_operacion(
        "Reserva de sala con duración inválida (12 horas)",
        lambda: sistema.crear_reserva(ana, sala, 12))
    ejecutar_operacion(
        "Reserva de un servicio no disponible",
        lambda: reservar_servicio_no_disponible(sistema, carlos, equipo))
    ejecutar_operacion(
        "Procesar una reserva sin confirmarla antes",
        lambda: flujo_reserva(sistema, carlos, sala, 2, confirmar=False))
    ejecutar_operacion(
        "Procesar una reserva con un descuento inconsistente (150 %)",
        lambda: flujo_reserva(sistema, ana, asesoria, 1, descuento=1.5))
    ejecutar_operacion(
        "Cancelar una reserva dos veces",
        lambda: crear_y_cancelar_dos_veces(sistema, ana, sala))
    ejecutar_operacion(
        "Reserva de un cliente que no está registrado en el sistema",
        lambda: sistema.crear_reserva(Cliente("Pedro Díaz", "pedro.diaz@correo.com", "3151234567"), sala, 2))

    # ---------------- RESUMEN ----------------
    print("\n" + "=" * 62)
    print(" RESUMEN FINAL (el programa nunca se detuvo)")
    print("=" * 62)
    print(f"Operaciones simuladas : {contador_operaciones}")
    print(f"Clientes registrados  : {len(sistema.listar_clientes())}")
    print(f"Servicios registrados : {len(sistema.listar_servicios())}")
    print(f"Reservas creadas      : {len(sistema.listar_reservas())}")
    print("\nReservas:")
    for reserva in sistema.listar_reservas():
        print("  " + reserva.descripcion())

    registrar("INFO", "Fin de la simulación de Software FJ.")
    print(f"\nContenido del archivo de logs ({ARCHIVO_LOG}):\n")
    print(leer_log())


# El programa solo arranca si se ejecuta este archivo directamente.
if __name__ == "__main__":
    main()
