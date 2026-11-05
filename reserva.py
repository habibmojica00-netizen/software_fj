"""Clase Reserva: integra cliente, servicio, duración y estado."""
import logging
from enum import Enum

from entidades import Cliente, Entidad
from excepciones import (OperacionNoPermitidaError, ReservaInvalidaError,
                         ServicioInvalidoError, ServicioNoDisponibleError,
                         SoftwareFJError)
from servicios import IVA, Servicio

log = logging.getLogger("softwarefj")


class EstadoReserva(Enum):
    PENDIENTE = "Pendiente"
    CONFIRMADA = "Confirmada"
    CANCELADA = "Cancelada"
    FALLIDA = "Fallida"


class Reserva(Entidad):
    def __init__(self, identificador, cliente, servicio, horas):
        super().__init__(identificador)
        if not isinstance(cliente, Cliente):
            raise ReservaInvalidaError("La reserva requiere un Cliente válido.")
        if not isinstance(servicio, Servicio):
            raise ReservaInvalidaError("La reserva requiere un Servicio válido.")
        self.cliente = cliente
        self.servicio = servicio
        self.horas = horas
        self.estado = EstadoReserva.PENDIENTE
        self.costo_total = None

    def procesar(self, descuento=0.0):
        """Valida y calcula el costo de la reserva (try/except/else/finally)."""
        if self.estado is not EstadoReserva.PENDIENTE:
            raise OperacionNoPermitidaError(
                f"Solo se procesan reservas pendientes (estado: {self.estado.value}).")
        try:
            if not self.servicio.disponible:
                raise ServicioNoDisponibleError(
                    f"El servicio '{self.servicio.nombre}' no está disponible.")
            costo = self.servicio.calcular_costo(self.horas, IVA, descuento)
        except ServicioInvalidoError as error:
            # Encadenamiento de excepciones: se conserva la causa original.
            self.estado = EstadoReserva.FALLIDA
            raise ReservaInvalidaError(
                f"Reserva {self.identificador} inválida: {error}") from error
        except SoftwareFJError:
            self.estado = EstadoReserva.FALLIDA
            raise
        else:
            self.costo_total = costo
            log.info("Reserva %s procesada. Costo total: $%s", self.identificador, f"{costo:,.2f}")
            return costo
        finally:
            log.info("Fin de procesamiento de reserva %s (estado: %s)",
                     self.identificador, self.estado.value)

    def confirmar(self):
        if self.estado is not EstadoReserva.PENDIENTE or self.costo_total is None:
            raise OperacionNoPermitidaError(
                "Debe procesar la reserva antes de confirmarla y no puede estar cerrada.")
        self.estado = EstadoReserva.CONFIRMADA
        log.info("Reserva %s CONFIRMADA.", self.identificador)

    def cancelar(self):
        if self.estado in (EstadoReserva.CANCELADA, EstadoReserva.FALLIDA):
            raise OperacionNoPermitidaError(
                f"No se puede cancelar una reserva {self.estado.value.lower()}.")
        self.estado = EstadoReserva.CANCELADA
        log.info("Reserva %s CANCELADA.", self.identificador)

    def describir(self):
        costo = f"${self.costo_total:,.2f}" if self.costo_total else "sin calcular"
        return (f"Reserva {self.identificador} [{self.estado.value}] - {self.cliente.nombre} / "
                f"{self.servicio.nombre} / {self.horas} h / {costo}")