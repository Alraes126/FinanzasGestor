from models.database import DatabaseManager
from utils.validators import Validator
from datetime import datetime
from typing import List, Dict, Optional, Tuple

class TransaccionesController:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
        self.validator = Validator()
        print("🚀 Controlador de Transacciones inicializado")

    def agregar_transaccion(self, datos: dict) -> Tuple[bool, str, Optional[int]]:
        """Agrega una nueva transacción."""
        if not datos:
            return False, "Datos vacíos", None

        if 'monto' not in datos:
            return False, "Monto requerido", None

        monto_valido, monto = self.validator.validar_monto(str(datos['monto']))
        if not monto_valido:
            return False, "Monto inválido", None

        if 'tipo' not in datos or datos['tipo'] not in ['INGRESO', 'GASTO']:
            return False, "Tipo inválido", None

        if 'descripcion' not in datos or not datos['descripcion']:
            return False, "Descripción requerida", None

        if 'fecha' not in datos:
            datos['fecha'] = datetime.now().strftime('%Y-%m-%d')

        monto_final = monto if datos['tipo'] == 'INGRESO' else -monto

        try:
            query = """
                INSERT INTO transacciones (monto, tipo, categoria_id, descripcion, fecha)
                VALUES (?, ?, ?, ?, ?)
            """
            params = (
                monto_final,
                datos['tipo'],
                datos.get('categoria_id', 1),
                datos['descripcion'],
                datos['fecha']
            )

            cursor = self.db.execute_query(query, params)
            self.db.connection.commit()
            transaccion_id = cursor.lastrowid

            return True, "Transacción agregada exitosamente", transaccion_id

        except Exception as e:
            return False, f"Error: {str(e)}", None

    def obtener_transacciones(self, limite: int = 100) -> List[Dict]:
        """Obtiene transacciones recientes"""
        query = """
            SELECT t.*, c.nombre as categoria_nombre, c.color as categoria_color
            FROM transacciones t
            LEFT JOIN categorias c ON t.categoria_id = c.id
            ORDER BY t.fecha DESC, t.id DESC
            LIMIT ?
        """
        return self.db.fetch_all(query, (limite,))

    
