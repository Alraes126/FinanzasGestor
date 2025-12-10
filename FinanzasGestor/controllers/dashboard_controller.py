from models.database import DatabaseManager
from datetime import datetime, timedelta
from typing import Dict

class DashboardController:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
        print("🚀 Controlador del Dashboard inicializado")

    def obtener_balance_total(self) -> float:
        """Calcula el balance total"""
        result = self.db.fetch_one("SELECT SUM(monto) as total FROM transacciones")
        return result['total'] if result and result['total'] else 0.0

    def obtener_resumen_mensual(self) -> Dict:
        """Resumen del mes actual"""
        hoy = datetime.now()
        primer_dia = hoy.replace(day=1).strftime('%Y-%m-%d')
        ultimo_dia = (hoy.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
        ultimo_dia_str = ultimo_dia.strftime('%Y-%m-%d')

        query = """
            SELECT
                SUM(CASE WHEN tipo = 'INGRESO' THEN monto ELSE 0 END) as ingresos,
                SUM(CASE WHEN tipo = 'GASTO' THEN ABS(monto) ELSE 0 END) as gastos
            FROM transacciones
            WHERE fecha BETWEEN ? AND ?
        """

        result = self.db.fetch_one(query, (primer_dia, ultimo_dia_str))

        if result:
            ingresos = result['ingresos'] or 0.0
            gastos = result['gastos'] or 0.0
            balance = ingresos - gastos

            return {
                'ingresos': ingresos,
                'gastos': gastos,
                'balance': balance,
                'mes': hoy.strftime('%B %Y')
            }

        return {'ingresos': 0.0, 'gastos': 0.0, 'balance': 0.0, 'mes': hoy.strftime('%B %Y')}
