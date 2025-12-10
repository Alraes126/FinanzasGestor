from dataclasses import dataclass
from typing import Optional
from datetime import datetime

@dataclass
class Transaccion:
    id: Optional[int] = None
    monto: float = 0.0
    tipo: str = "GASTO"  # 'INGRESO' o 'GASTO'
    categoria_id: int = 0
    descripcion: str = ""
    fecha: str = ""  # YYYY-MM-DD
    created_at: Optional[str] = None

    @property
    def monto_formateado(self) -> str:
        """Retorna el monto formateado con signo"""
        signo = "+" if self.tipo == "INGRESO" else "-"
        return f"{signo}${abs(self.monto):,.2f}"

    @property
    def color(self) -> str:
        """Color según tipo de transacción"""
        return "#4CAF50" if self.tipo == "INGRESO" else "#F44336"

    def to_dict(self) -> dict:
        """Convierte a diccionario para la UI"""
        return {
            "id": self.id,
            "monto": self.monto,
            "tipo": self.tipo,
            "categoria_id": self.categoria_id,
            "descripcion": self.descripcion,
            "fecha": self.fecha,
            "monto_formateado": self.monto_formateado,
            "color": self.color
        }
