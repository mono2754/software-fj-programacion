# Software FJ – Gestión de clientes, servicios y reservas

Proyecto de la **Fase 4** del curso **Programación (213023) – UNAD**.
Sistema orientado a objetos en Python, **sin base de datos**, que gestiona clientes,
servicios y reservas y sigue funcionando aunque ocurran errores. Todos los errores y
eventos se guardan en un archivo de logs.

## Cómo ejecutarlo

Requiere Python 3.8 o superior (no necesita instalar librerías).

```bash
python main.py
```

El programa simula 18 operaciones (válidas e inválidas), muestra el resultado de cada una
y al final imprime el contenido del archivo `logs/eventos.log`.

## Estructura

| Archivo | Contenido |
|---|---|
| `main.py` | Programa principal: simula 18 operaciones y muestra el resumen |
| `entidad.py` | Clase abstracta `Entidad` (id único para cada objeto) |
| `cliente.py` | Clase `Cliente` con validaciones y datos encapsulados |
| `servicio.py` | Clase abstracta `Servicio` y sus hijas `ReservaSala`, `AlquilerEquipo`, `AsesoriaEspecializada` |
| `reserva.py` | Clase `Reserva` (confirmar, cancelar y procesar) |
| `sistema.py` | Clase `SistemaFJ` con las listas internas de clientes, servicios y reservas |
| `excepciones.py` | Excepciones personalizadas |
| `logger.py` | Escritura y lectura del archivo de logs |
| `logs/eventos.log` | Registro de eventos y errores de la última ejecución |

## Conceptos de POO aplicados

- **Abstracción:** clases abstractas `Entidad` y `Servicio`.
- **Herencia:** `Cliente`, `Servicio` y `Reserva` heredan de `Entidad`; los tres servicios heredan de `Servicio`.
- **Polimorfismo:** `calcular_costo()`, `describir()` y `validar_parametros()` se sobrescriben en cada servicio.
- **Encapsulación:** atributos privados con propiedades que validan los datos.
- **Sobrecarga:** `calcular_costo_total(duracion, impuesto=None, descuento=None)` se puede llamar de varias formas.

## Manejo de excepciones

- Excepciones propias: `DatosInvalidosError`, `ParametroFaltanteError`, `OperacionNoPermitidaError`,
  `ServicioNoDisponibleError`, `ReservaError` y `CalculoInconsistenteError` (todas heredan de `SoftwareFJError`).
- Bloques `try/except`, `try/except/else` y `try/except/else/finally` (por ejemplo en `Reserva.procesar()`).
- Encadenamiento de excepciones con `raise ... from ...` (por ejemplo en `Reserva.__init__()` y `Reserva.procesar()`).
- Cada error se registra en `logs/eventos.log` y el programa continúa.
