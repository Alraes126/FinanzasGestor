from models.database import DatabaseManager
from datetime import datetime, timedelta
from typing import List, Dict
import os
import openpyxl
from openpyxl.styles import Font, Alignment
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors

class ReportesController:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
        print("🚀 Controlador de Reportes inicializado")

    def obtener_historial_mensual(self, meses: int = 6) -> List[Dict]:
        """Obtiene el historial de ingresos y gastos de los últimos N meses."""
        historial = []
        hoy = datetime.now()
        for i in range(meses - 1, -1, -1):
            mes_actual = hoy - timedelta(days=i * 30)
            primer_dia = mes_actual.replace(day=1)
            siguiente_mes = (primer_dia + timedelta(days=32)).replace(day=1)
            ultimo_dia = siguiente_mes - timedelta(days=1)

            query = """
                SELECT
                    SUM(CASE WHEN tipo = 'INGRESO' THEN monto ELSE 0 END) as ingresos,
                    ABS(SUM(CASE WHEN tipo = 'GASTO' THEN monto ELSE 0 END)) as gastos
                FROM transacciones
                WHERE fecha BETWEEN ? AND ?
            """
            result = self.db.fetch_one(query, (primer_dia.strftime('%Y-%m-%d'), ultimo_dia.strftime('%Y-%m-%d')))
            
            historial.append({
                "mes": primer_dia.strftime("%b %Y"),
                "ingresos": result['ingresos'] if result and result['ingresos'] else 0,
                "gastos": result['gastos'] if result and result['gastos'] else 0,
            })
        return historial

    def _crear_directorio_reportes(self):
        if not os.path.exists("reports"):
            os.makedirs("reports")

    def generar_reporte_excel(self, resumen: Dict, transacciones: List[Dict]) -> str:
        """Genera un reporte en formato Excel."""
        self._crear_directorio_reportes()
        filepath = f"reports/Reporte_Financiero_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Reporte Financiero"

        # Título
        ws['A1'] = "Reporte Financiero Mensual"
        ws['A1'].font = Font(bold=True, size=16)
        ws.merge_cells('A1:D1')

        # Resumen
        ws['A3'] = "Resumen del Mes"
        ws['A3'].font = Font(bold=True, size=12)
        ws.merge_cells('A3:B3')

        ws['A4'] = "Ingresos Totales:"
        ws['B4'] = resumen.get('ingresos', 0)
        ws['B4'].number_format = '"$"#,##0.00'
        ws['A5'] = "Gastos Totales:"
        ws['B5'] = resumen.get('gastos', 0)
        ws['B5'].number_format = '"$"#,##0.00'
        ws['A6'] = "Balance:"
        ws['B6'] = resumen.get('balance', 0)
        ws['B6'].number_format = '"$"#,##0.00'

        # Transacciones
        ws['A8'] = "Últimas Transacciones"
        ws['A8'].font = Font(bold=True, size=12)
        ws.merge_cells('A8:D8')

        headers = ["Fecha", "Categoría", "Descripción", "Monto"]
        ws.append(headers)
        for cell in ws[9]:
            cell.font = Font(bold=True)

        for t in transacciones:
            monto = t['monto'] if t['tipo'] == 'INGRESO' else -t['monto']
            ws.append([
                t['fecha'],
                t['categoria_nombre'],
                t['descripcion'],
                monto
            ])
        
        # Estilos
        for col in ['A', 'B', 'C', 'D']:
            ws.column_dimensions[col].width = 20
        for row in ws.iter_rows(min_row=9, max_row=len(transacciones) + 9, min_col=4, max_col=4):
            for cell in row:
                cell.number_format = '"$"#,##0.00'

        wb.save(filepath)
        return filepath

    def generar_reporte_pdf(self, resumen: Dict, transacciones: List[Dict]) -> str:
        """Genera un reporte en formato PDF."""
        self._crear_directorio_reportes()
        filepath = f"reports/Reporte_Financiero_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        doc = SimpleDocTemplate(filepath, pagesize=letter)
        styles = getSampleStyleSheet()
        story = []

        # Título
        story.append(Paragraph("Reporte Financiero Mensual", styles['h1']))
        story.append(Spacer(1, 12))

        # Resumen
        story.append(Paragraph("Resumen del Mes", styles['h2']))
        resumen_data = [
            ["Ingresos Totales:", f"${resumen.get('ingresos', 0):,.2f}"],
            ["Gastos Totales:", f"${resumen.get('gastos', 0):,.2f}"],
            ["Balance:", f"${resumen.get('balance', 0):,.2f}"],
        ]
        resumen_table = Table(resumen_data)
        resumen_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ]))
        story.append(resumen_table)
        story.append(Spacer(1, 24))

        # Transacciones
        story.append(Paragraph("Últimas Transacciones", styles['h2']))
        trans_data = [["Fecha", "Categoría", "Descripción", "Monto"]]
        for t in transacciones:
            monto_str = f"+${t['monto']:,.2f}" if t['tipo'] == 'INGRESO' else f"-${abs(t['monto']):,.2f}"
            trans_data.append([t['fecha'], t['categoria_nombre'], t['descripcion'], monto_str])

        trans_table = Table(trans_data)
        trans_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(trans_table)

        doc.build(story)
        return filepath
