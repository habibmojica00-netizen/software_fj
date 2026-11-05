"""Clase abstracta Entidad y clase Cliente (con encapsulación y validaciones)."""
import re
from abc import ABC, abstractmethod

from excepciones import ClienteInvalidoError, ParametroFaltanteError


class Entidad(ABC):
    """Clase abstracta que representa cualquier entidad general del sistema."""

    def __init__(self, identificador):
        if identificador is None or str(identificador).strip() == "":
            raise ParametroFaltanteError("La entidad requiere un identificador.")
        self.__identificador = str(identificador)  # atributo privado

    @property
    def identificador(self):
        """Identificador de solo lectura."""
        return self.__identificador

    @abstractmethod
    def describir(self):
        """Devuelve una descripción en texto de la entidad."""

    def __str__(self):
        return self.describir()


class Cliente(Entidad):
    """Cliente de Software FJ. Los datos personales están encapsulados."""

    _PATRON_CORREO = re.compile(r"^[\w.+-]+@[\w-]+\.[\w.-]+$")

    def __init__(self, identificador, nombre, documento, correo, telefono):
        super().__init__(identificador)
        # Cada asignación pasa por su setter, que valida el dato.
        self.nombre = nombre
        self.documento = documento
        self.correo = correo
        self.telefono = telefono

    # ----- nombre -----
    @property
    def nombre(self):
        return self.__nombre

    @nombre.setter
    def nombre(self, valor):
        if valor is None or not str(valor).strip():
            raise ClienteInvalidoError("El nombre es obligatorio.")
        valor = str(valor).strip()
        if len(valor) < 3 or not all(c.isalpha() or c.isspace() for c in valor):
            raise ClienteInvalidoError(f"Nombre inválido: '{valor}'.")
        self.__nombre = valor

    # ----- documento -----
    @property
    def documento(self):
        return self.__documento

    @documento.setter
    def documento(self, valor):
        try:
            texto = str(valor).strip()
            int(texto)  # falla con ValueError si no es numérico
        except ValueError as error:
            raise ClienteInvalidoError(
                f"El documento debe ser numérico: '{valor}'.") from error
        if not 6 <= len(texto) <= 12:
            raise ClienteInvalidoError("El documento debe tener entre 6 y 12 dígitos.")
        self.__documento = texto

    # ----- correo -----
    @property
    def correo(self):
        return self.__correo

    @correo.setter
    def correo(self, valor):
        if valor is None or not self._PATRON_CORREO.match(str(valor).strip()):
            raise ClienteInvalidoError(f"Correo inválido: '{valor}'.")
        self.__correo = str(valor).strip().lower()

    # ----- teléfono -----
    @property
    def telefono(self):
        return self.__telefono

    @telefono.setter
    def telefono(self, valor):
        texto = str(valor).strip() if valor is not None else ""
        if not (texto.isdigit() and len(texto) == 10):
            raise ClienteInvalidoError(f"El teléfono debe tener 10 dígitos: '{valor}'.")
        self.__telefono = texto

    def describir(self):
        return f"Cliente {self.identificador}: {self.nombre} (doc. {self.documento}, {self.correo})"