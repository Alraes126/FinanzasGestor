from typing import Tuple

class Validator:
    """Clase para validar datos de entrada."""

    def validar_monto(self, monto_str: str) -> Tuple[bool, float]:
        """
        Valida que una cadena sea un monto numérico válido y positivo.
        Retorna (True, float_value) si es válido, o (False, 0.0) si no.
        """
        if not monto_str:
            return False, 0.0
        try:
            monto = float(monto_str.replace(",", ""))
            if monto >= 0:
                return True, monto
            else:
                return False, 0.0
        except ValueError:
            return False, 0.0

