"""Excepciones personalizadas del sistema Software FJ.

Todas heredan de SoftwareFJError, de modo que el sistema pueda capturar
cualquier error propio con un solo `except SoftwareFJError`.
"""


class SoftwareFJError(Exception):
    """Excepción base de la aplicación."""


class ParametroFaltanteError(SoftwareFJError):
    """Se omitió un parámetro obligatorio (None o cadena vacía)."""


class ClienteInvalidoError(SoftwareFJError):
    """Los datos de un cliente no cumplen las validaciones."""


class ServicioInvalidoError(SoftwareFJError):
    """Los parámetros de un servicio o de su uso son inválidos."""


class ServicioNoDisponibleError(SoftwareFJError):
    """El servicio solicitado no está disponible."""


class ReservaInvalidaError(SoftwareFJError):
    """Intento de reserva incorrecto."""


class OperacionNoPermitidaError(SoftwareFJError):
    """La operación no es válida para el estado actual del objeto."""


class CalculoInconsistenteError(SoftwareFJError):
    """El cálculo de costos produjo un resultado inconsistente."""