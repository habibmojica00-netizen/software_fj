"""Software FJ - Sistema integral de gestión de clientes, servicios y reservas.

Ejecución:  python main.py
Simula 12 operaciones (válidas e inválidas) y registra todo en eventos.log.
"""
import logging

from entidades import Cliente
from excepciones import SoftwareFJError
from reserva import Reserva
from servicios import AlquilerEquipo, AsesoriaEspecializada, ReservaSala

# ---------- Configuración del archivo de logs ----------
logging.basicConfig(
    filename="eventos.log", filemode="w", level=logging.INFO, encoding="utf-8",
    format="%(asctime)s | %(levelname)-8s | %(message)s")
log = logging.getLogger("softwarefj")


class GestorSoftwareFJ:
    """Administra clientes, servicios y reservas en listas internas (sin BD)."""

    def __init__(self):
        self.clientes, self.servicios, self.reservas = [], [], []

    def _ejecutar(self, titulo, funcion):
        """Ejecuta una operación; ante cualquier error lo registra y continúa."""
        print(f"\n▶️ {titulo}")
        try:
            resultado = funcion()
        except SoftwareFJError as error:
            log.error("%s -> %s: %s", titulo, type(error).__name__, error)
            if error.__cause__:
                log.error("   causa original: %s: %s", type(error.__cause__).__name__, error.__cause__)
            print(f"   ✖️ {type(error).__name__}: {error}")
        except Exception as error:  # error inesperado: el programa no se detiene
            log.critical("%s -> ERROR INESPERADO %s: %s", titulo, type(error).__name__, error)
            print(f"   ✖️ Error inesperado: {error}")
        else:
            log.info("%s -> OK", titulo)
            print(f"   ✔️ {resultado}")
            return resultado
        finally:
            log.info("Operación finalizada: %s", titulo)

    def registrar_cliente(self, *datos):
        cliente = Cliente(f"C{len(self.clientes) + 1:03d}", *datos)
        self.clientes.append(cliente)
        return cliente

    def agregar_servicio(self, clase, *datos):
        servicio = clase(f"S{len(self.servicios) + 1:03d}", *datos)
        self.servicios.append(servicio)
        return servicio

    def crear_reserva(self, cliente, servicio, horas, descuento=0.0):
        reserva = Reserva(f"R{len(self.reservas) + 1:03d}", cliente, servicio, horas)
        self.reservas.append(reserva)
        reserva.procesar(descuento)
        reserva.confirmar()
        return reserva


def simular():
    g = GestorSoftwareFJ()
    run = g._ejecutar

    # 1-3 Clientes (válido, inválido, inválido)
    ana = run("1. Registrar cliente válido (Ana Pérez)",
              lambda: g.registrar_cliente("Ana Pérez", "1065432100", "ana@correo.com", "3001234567"))
    run("2. Registrar cliente con correo inválido",
        lambda: g.registrar_cliente("Luis Gómez", "1065432101", "luis-correo", "3009876543"))
    run("3. Registrar cliente con documento no numérico",
        lambda: g.registrar_cliente("Marta Ruiz", "ABC123", "marta@correo.com", "3001112233"))
    luis = run("4. Registrar cliente válido (Luis Gómez)",
               lambda: g.registrar_cliente("Luis Gómez", "1065432101", "luis@correo.com", "3009876543"))

    # 5-7 Servicios (válido, válido, inválido)
    sala = run("5. Crear servicio: sala de reuniones",
               lambda: g.agregar_servicio(ReservaSala, "Sala Ejecutiva", 50000, 10))
    equipo = run("6. Crear servicio: alquiler de proyectores",
                 lambda: g.agregar_servicio(AlquilerEquipo, "Proyector HD", 15000, 3))
    run("7. Crear asesoría con nivel inexistente",
        lambda: g.agregar_servicio(AsesoriaEspecializada, "Asesoría IA", 80000, "experto"))
    asesoria = run("7b. Crear asesoría senior válida",
                   lambda: g.agregar_servicio(AsesoriaEspecializada, "Asesoría en Python", 80000, "senior"))

    # 8-12 Reservas
    run("8. Reserva exitosa de sala (3 h)", lambda: g.crear_reserva(ana, sala, 3))
    run("9. Reserva con duración inválida (20 h)", lambda: g.crear_reserva(luis, sala, 20))
    sala_mantenimiento = g.agregar_servicio(ReservaSala, "Sala Auditorio", 90000, 50, False)
    run("10. Reserva de servicio no disponible", lambda: g.crear_reserva(ana, sala_mantenimiento, 2))
    run("11. Reserva de equipos con descuento del 10 %", lambda: g.crear_reserva(luis, equipo, 5, 0.10))
    run("12. Reserva con descuento inconsistente (150 %)", lambda: g.crear_reserva(ana, asesoria, 2, 1.5))
    r = run("13. Reserva de asesoría senior (2 h)", lambda: g.crear_reserva(luis, asesoria, 2))
    run("14. Cancelar reserva existente", lambda: (r.cancelar(), r)[1])
    run("15. Cancelar de nuevo (operación no permitida)", lambda: r.cancelar())
    run("16. Reserva con cliente inexistente (None)", lambda: g.crear_reserva(None, sala, 2))

    # Resumen polimórfico
    print("\n" + "=" * 70 + "\nRESUMEN FINAL")
    print("Clientes:", *g.clientes, sep="\n  ")
    print("Servicios:", *g.servicios, sep="\n  ")
    print("Reservas:", *g.reservas, sep="\n  ")
    print("\nEl programa terminó sin interrupciones. Revise eventos.log")


if __name__ == "__main__":
    simular()