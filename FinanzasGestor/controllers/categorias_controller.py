from models.database import DatabaseManager
from datetime import datetime
from typing import List, Dict, Tuple

class CategoriasController:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
        print("ontrolador de Categorías inicializado")

    def obtener_categorias(self) -> List[Dict]:
        """Obtiene todas las categorías"""
        query = "SELECT id, nombre, tipo FROM categorias ORDER BY nombre"
        return self.db.fetch_all(query)

    def obtener_gastos_por_categoria(self) -> List[Dict]:
        """Calcula el total de gastos por categoría para el mes actual."""
        hoy = datetime.now()
        primer_dia = hoy.replace(day=1).strftime('%Y-%m-%d')
        
        query = """
            SELECT 
                c.nombre,
                c.color,
                ABS(SUM(t.monto)) as total
            FROM transacciones t
            JOIN categorias c ON t.categoria_id = c.id
            WHERE t.tipo = 'GASTO' AND t.fecha >= ?
            GROUP BY c.id, c.nombre, c.color
            HAVING total > 0
            ORDER BY total DESC
        """
        return self.db.fetch_all(query, (primer_dia,))

    def obtener_resumen_por_categoria(self) -> List[Dict]:
        """Obtiene el balance de ingresos y gastos para cada categoría en el mes actual."""
        hoy = datetime.now()
        primer_dia = hoy.replace(day=1).strftime('%Y-%m-%d')

        query = """
            SELECT
                c.id,
                c.nombre,
                c.tipo,
                c.color,
                c.presupuesto_maximo,
                COALESCE(SUM(CASE WHEN t.tipo = 'INGRESO' THEN t.monto ELSE 0 END), 0) as ingresos,
                COALESCE(ABS(SUM(CASE WHEN t.tipo = 'GASTO' THEN t.monto ELSE 0 END)), 0) as gastos
            FROM categorias c
            LEFT JOIN transacciones t ON c.id = t.categoria_id AND t.fecha >= ?
            GROUP BY c.id, c.nombre, c.tipo, c.color, c.presupuesto_maximo
            ORDER BY c.tipo, (ingresos + gastos) DESC
        """
        return self.db.fetch_all(query, (primer_dia,))

    def agregar_categoria(self, nombre: str, tipo: str, presupuesto: float, color: str) -> Tuple[bool, str]:
        """Agrega una nueva categoría."""
        if not all([nombre, tipo, color]):
            return False, "Nombre, tipo y color son requeridos."
        try:
            query = "INSERT INTO categorias (nombre, tipo, presupuesto_maximo, color) VALUES (?, ?, ?, ?)"
            self.db.execute_query(query, (nombre, tipo, presupuesto, color))
            self.db.connection.commit()
            return True, "Categoría agregada exitosamente."
        except Exception as e:
            return False, f"Error al agregar categoría: {e}"

    def actualizar_categoria(self, cat_id: int, nombre: str, tipo: str, presupuesto: float, color: str) -> Tuple[bool, str]:
        """Actualiza una categoría existente."""
        if not all([cat_id, nombre, tipo, color]):
            return False, "ID, nombre, tipo y color son requeridos."
        try:
            query = "UPDATE categorias SET nombre = ?, tipo = ?, presupuesto_maximo = ?, color = ? WHERE id = ?"
            self.db.execute_query(query, (nombre, tipo, presupuesto, color, cat_id))
            self.db.connection.commit()
            return True, "Categoría actualizada exitosamente."
        except Exception as e:
            return False, f"Error al actualizar categoría: {e}"

    def eliminar_categoria(self, cat_id: int) -> Tuple[bool, str]:
        """Elimina una categoría."""
        try:
            query = "DELETE FROM categorias WHERE id = ?"
            self.db.execute_query(query, (cat_id,))
            self.db.connection.commit()
            return True, "Categoría eliminada exitosamente."
        except Exception as e:
            # SQLite devuelve un error de 'FOREIGN KEY constraint failed'
            if "FOREIGN KEY" in str(e) or "constraint failed" in str(e).lower():
                return False, "No se puede eliminar: la categoría está siendo usada por transacciones."
            return False, f"Error al eliminar categoría: {e}"
