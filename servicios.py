"""Clase abstracta Servicio y tres servicios especializados."""
from abc import abstractmethod

from entidades import Entidad
from excepciones import (CalculoInconsistenteError, ParametroFaltanteError,
                         ServicioInvalidoError)

IVA = 0.19  # impuesto por defecto


class Servicio(Entidad):
    """Clase abstracta de la que heredan todos los servicios."""

    def __init__(self, identificador, nombre, tarifa_hora, disponible=True):
        super().__init__(identificador)
        if not nombre or not str(nombre).strip():
            raise ParametroFaltanteError("El servicio requiere un nombre.")
        try:
            tarifa = float(tarifa_hora)
        except (TypeError, ValueError) as error:
            raise ServicioInvalidoError(f"Tarifa no numérica: '{tarifa_hora}'.") from error
        if tarifa <= 0:
            raise ServicioInvalidoError("La tarifa por hora debe ser mayor que cero.")
        self.nombre = str(nombre).strip()
        self._tarifa_hora = tarifa
        self.disponible = bool(disponible)

    @property
    def tarifa_hora(self):
        return self._tarifa_hora

    # ----- métodos abstractos (se sobrescriben en cada servicio) -----
    @abstractmethod
    def calcular_costo_base(self, horas):
        """Costo antes de impuestos y descuentos."""

    @abstractmethod
    def validar_parametros(self, horas):
        """Lanza ServicioInvalidoError si la duración/parámetros no son válidos."""

    # ----- método "sobrecargado" -----
    def calcular_costo(self, horas, impuesto=0.0, descuento=0.0):
        """Calcula el costo final. Python no tiene sobrecarga nativa, por lo que
        se simulan varias variantes con parámetros opcionales:

        * calcular_costo(h)                      -> costo base
        * calcular_costo(h, impuesto=0.19)       -> con impuesto
        * calcular_costo(h, descuento=0.10)      -> con descuento
        * calcular_costo(h, 0.19, 0.10)          -> con impuesto y descuento
        """
        self.validar_parametros(horas)
        if not 0 <= descuento <= 1 or impuesto < 0:
            raise CalculoInconsistenteError(
                f"Impuesto ({impuesto}) o descuento ({descuento}) fuera de rango.")
        total = self.calcular_costo_base(horas) * (1 - descuento) * (1 + impuesto)
        if total <= 0:
            raise CalculoInconsistenteError("El costo calculado no es positivo.")
        return round(total, 2)

    def describir(self):
        estado = "disponible" if self.disponible else "NO disponible"
        return f"{self.__class__.__name__} '{self.nombre}' ({estado}), ${self.tarifa_hora:,.0f}/hora"


class ReservaSala(Servicio):
    """Reserva de salas de reuniones."""

    def __init__(self, identificador, nombre, tarifa_hora, capacidad, disponible=True):
        super().__init__(identificador, nombre, tarifa_hora, disponible)
        if not isinstance(capacidad, int) or capacidad <= 0:
            raise ServicioInvalidoError("La capacidad debe ser un entero positivo.")
        self.capacidad = capacidad

    def validar_parametros(self, horas):
        if not isinstance(horas, (int, float)) or not 1 <= horas <= 12:
            raise ServicioInvalidoError("Una sala se reserva entre 1 y 12 horas.")

    def calcular_costo_base(self, horas):
        return self.tarifa_hora * horas

    def describir(self):
        return super().describir() + f", capacidad {self.capacidad} personas"


class AlquilerEquipo(Servicio):
    """Alquiler de equipos (portátiles, proyectores, etc.)."""

    def __init__(self, identificador, nombre, tarifa_hora, cantidad, disponible=True):
        super().__init__(identificador, nombre, tarifa_hora, disponible)
        if not isinstance(cantidad, int) or cantidad <= 0:
            raise ServicioInvalidoError("La cantidad de equipos debe ser un entero positivo.")
        self.cantidad = cantidad

    def validar_parametros(self, horas):
        if not isinstance(horas, (int, float)) or not 1 <= horas <= 72:
            raise ServicioInvalidoError("Un equipo se alquila entre 1 y 72 horas.")

    def calcular_costo_base(self, horas):
        return self.tarifa_hora * horas * self.cantidad

    def describir(self):
        return super().describir() + f", {self.cantidad} unidad(es)"


class AsesoriaEspecializada(Servicio):
    """Asesoría con un especialista; el nivel 'senior' tiene recargo del 50 %."""

    NIVELES = {"junior": 1.0, "senior": 1.5}

    def __init__(self, identificador, nombre, tarifa_hora, nivel, disponible=True):
        super().__init__(identificador, nombre, tarifa_hora, disponible)
        if nivel not in self.NIVELES:
            raise ServicioInvalidoError(f"Nivel desconocido '{nivel}'. Use junior o senior.")
        self.nivel = nivel

    def validar_parametros(self, horas):
        if not isinstance(horas, (int, float)) or not 0.5 <= horas <= 8:
            raise ServicioInvalidoError("Una asesoría dura entre 0.5 y 8 horas.")

    def calcular_costo_base(self, horas):
        return self.tarifa_hora * horas * self.NIVELES[self.nivel]

    def describir(self):
        return super().describir() + f", nivel {self.nivel}"