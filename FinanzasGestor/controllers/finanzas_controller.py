from typing import List, Dict, Optional, Tuple

# Importar los controladores especializados
from .transacciones_controller import TransaccionesController
from .categorias_controller import CategoriasController
from .dashboard_controller import DashboardController
from .reportes_controller import ReportesController
from models.database import DatabaseManager

class FinanzasController:
    """
   controlador de controladorex xdxdxdxd
   facade
    """

    def __init__(self):
        # Instancia única de DatabaseManager
        self.db = DatabaseManager()

        # Instanciar controladores especializados pasando el manejador de BD
        self.transacciones_controller = TransaccionesController(self.db)
        self.categorias_controller = CategoriasController(self.db)
        self.dashboard_controller = DashboardController(self.db)
        self.reportes_controller = ReportesController(self.db)
        
        print(" Controlador Principal de Finanzas inicializado")

    # ========== TRANSACCIONESrrrrrr ==========
    # Delega las llamadas al controlador de transacciones

    def agregar_transaccion(self, datos: dict) -> Tuple[bool, str, Optional[int]]:
        return self.transacciones_controller.agregar_transaccion(datos)

    def obtener_transacciones(self, limite: int = 100) -> List[Dict]:
        return self.transacciones_controller.obtener_transacciones(limite)

    

    # ========== CATEGO=========
    # Delega las llamadas al controlador de categorías

    def obtener_categorias(self) -> List[Dict]:
        return self.categorias_controller.obtener_categorias()

    def obtener_gastos_por_categoria(self) -> List[Dict]:
        return self.categorias_controller.obtener_gastos_por_categoria()

    def obtener_resumen_por_categoria(self) -> List[Dict]:
        return self.categorias_controller.obtener_resumen_por_categoria()

    def agregar_categoria(self, nombre: str, tipo: str, presupuesto: float, color: str) -> Tuple[bool, str]:
        return self.categorias_controller.agregar_categoria(nombre, tipo, presupuesto, color)

    def actualizar_categoria(self, cat_id: int, nombre: str, tipo: str, presupuesto: float, color: str) -> Tuple[bool, str]:
        return self.categorias_controller.actualizar_categoria(cat_id, nombre, tipo, presupuesto, color)

    def eliminar_categoria(self, cat_id: int) -> Tuple[bool, str]:
        return self.categorias_controller.eliminar_categoria(cat_id)

    # ========== DASHBOARD ==========
    # Delega las llamadas al controlador del dashboard

    def obtener_balance_total(self) -> float:
        return self.dashboard_controller.obtener_balance_total()

    def obtener_resumen_mensual(self) -> Dict:
        return self.dashboard_controller.obtener_resumen_mensual()

    # ========== REPORTES ==========
    # Delega las llamadas al controlador de reportes

    def obtener_historial_mensual(self, meses: int = 6) -> List[Dict]:
        return self.reportes_controller.obtener_historial_mensual(meses)

    # ========== UTILIDADES ==========

    def cerrar_conexion(self):
        """Cierra la conexión a la BD."""
        self.db.close()