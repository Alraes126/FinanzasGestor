import flet as ft
import os
from typing import List, Dict

class ReportesView:
    def __init__(self, controller, page: ft.Page):
        self.controller = controller
        self.page = page
        self.chart = None

    def _generar_reporte(self, tipo: str):
        """Llama al controlador para generar un reporte y muestra un snackbar."""
        try:
            resumen = self.controller.obtener_resumen_mensual()
            transacciones = self.controller.obtener_transacciones(limite=50)
            
            filepath = ""
            if tipo == "excel":
                filepath = self.controller.reportes_controller.generar_reporte_excel(resumen, transacciones)
            elif tipo == "pdf":
                filepath = self.controller.reportes_controller.generar_reporte_pdf(resumen, transacciones)
            
            abs_path = os.path.abspath(filepath)
            self.page.snack_bar = ft.SnackBar(
                content=ft.Text(f"Reporte guardado en: {abs_path}"),
                action="OK",
            )
        except Exception as e:
            self.page.snack_bar = ft.SnackBar(ft.Text(f"Error al generar reporte: {e}"), bgcolor=ft.colors.RED)
        
        self.page.snack_bar.open = True
        self.page.update()

    def _crear_graficos_circulares(self) -> ft.ResponsiveRow:
        """Crea y devuelve una fila con los gráficos circulares de gastos e ingresos y sus leyendas."""
        categorias_resumen = self.controller.obtener_resumen_por_categoria()

        # --- Datos para Gráfico de Gastos ---
        gastos_data = [cat for cat in categorias_resumen if cat['gastos'] > 0]
        total_gastos = sum(cat['gastos'] for cat in gastos_data)
        
        gastos_sections = []
        legend_items_gastos = []
        for cat in gastos_data:
            porcentaje = (cat['gastos'] / total_gastos) * 100 if total_gastos > 0 else 0
            gastos_sections.append(
                ft.PieChartSection(
                    value=cat['gastos'],
                    title=f"{porcentaje:.1f}%",
                    color=cat['color'],
                    radius=60,
                    title_style=ft.TextStyle(size=10, color=ft.colors.WHITE, weight=ft.FontWeight.BOLD),
                )
            )
            legend_items_gastos.append(
                ft.Row([
                    ft.Container(width=15, height=15, bgcolor=cat['color'], border_radius=5),
                    ft.Text(f"{cat['nombre']}: ${cat['gastos']:,.2f}")
                ])
            )

        # --- Datos para Gráfico de Ingresos ---
        ingresos_data = [cat for cat in categorias_resumen if cat['ingresos'] > 0]
        total_ingresos = sum(cat['ingresos'] for cat in ingresos_data)

        ingresos_sections = []
        legend_items_ingresos = []
        for cat in ingresos_data:
            porcentaje = (cat['ingresos'] / total_ingresos) * 100 if total_ingresos > 0 else 0
            ingresos_sections.append(
                ft.PieChartSection(
                    value=cat['ingresos'],
                    title=f"{porcentaje:.1f}%",
                    color=cat['color'],
                    radius=60,
                    title_style=ft.TextStyle(size=10, color=ft.colors.WHITE, weight=ft.FontWeight.BOLD),
                )
            )
            legend_items_ingresos.append(
                ft.Row([
                    ft.Container(width=15, height=15, bgcolor=cat['color'], border_radius=5),
                    ft.Text(f"{cat['nombre']}: ${cat['ingresos']:,.2f}")
                ])
            )

        # --- Creación de Gráficos y Leyendas ---
        gastos_chart = ft.PieChart(
            sections=gastos_sections if gastos_sections else [ft.PieChartSection(1, color=ft.colors.GREY, radius=60)],
            center_space_radius=30,
            expand=True
        )
        
        ingresos_chart = ft.PieChart(
            sections=ingresos_sections if ingresos_sections else [ft.PieChartSection(1, color=ft.colors.GREY, radius=60)],
            center_space_radius=30,
            expand=True
        )

        gastos_leyenda = ft.Column(controls=legend_items_gastos, spacing=5, alignment=ft.MainAxisAlignment.CENTER)
        ingresos_leyenda = ft.Column(controls=legend_items_ingresos, spacing=5, alignment=ft.MainAxisAlignment.CENTER)

        return ft.ResponsiveRow(
            controls=[
                ft.Column([
                    ft.Text("Distribución de Gastos (Mes Actual)", size=16, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER),
                    ft.Row([gastos_chart, gastos_leyenda], vertical_alignment=ft.CrossAxisAlignment.CENTER, alignment=ft.MainAxisAlignment.CENTER)
                ], col={"md": 6}, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                ft.Column([
                    ft.Text("Distribución de Ingresos (Mes Actual)", size=16, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER),
                    ft.Row([ingresos_chart, ingresos_leyenda], vertical_alignment=ft.CrossAxisAlignment.CENTER, alignment=ft.MainAxisAlignment.CENTER)
                ], col={"md": 6}, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
            ],
            spacing=20,
            run_spacing=20,
            alignment=ft.MainAxisAlignment.CENTER
        )

    def build(self) -> ft.Column:
        """Construye la vista de reportes"""
        
        # --- Gráfico de Barras (Evolución Mensual) ---
        historial = self.controller.obtener_historial_mensual(meses=6)
        bar_groups = []
        for i, data in enumerate(historial):
            bar_groups.append(
                ft.BarChartGroup(
                    x=i,
                    bar_rods=[
                        ft.BarChartRod(from_y=0, to_y=data.get('ingresos', 0), width=15, color=ft.colors.GREEN, tooltip=f"Ingresos: ${data.get('ingresos', 0):,.2f}"),
                        ft.BarChartRod(from_y=0, to_y=data.get('gastos', 0), width=15, color=ft.colors.RED, tooltip=f"Gastos: ${data.get('gastos', 0):,.2f}"),
                    ]
                )
            )

        self.chart = ft.BarChart(
            bar_groups=bar_groups,
            bottom_axis=ft.ChartAxis(labels=[ft.ChartAxisLabel(value=i, label=ft.Text(data['mes'], size=10)) for i, data in enumerate(historial)]),
            left_axis=ft.ChartAxis(labels_size=40, title=ft.Text("Monto ($)"), title_size=14),
            expand=True,
            tooltip_bgcolor=ft.colors.with_opacity(0.5, ft.colors.GREY_300),
        )
        
        chart_container = ft.Container(content=self.chart, padding=20, border=ft.border.all(1, ft.colors.OUTLINE), border_radius=10, height=400)

        # --- Gráficos Circulares ---
        pie_charts_row = self._crear_graficos_circulares()

        # --- Botones de Exportación ---
        export_buttons = ft.Row(
            [
                ft.ElevatedButton("Exportar a Excel", icon=ft.icons.TABLE_CHART, on_click=lambda _: self._generar_reporte("excel")),
                ft.ElevatedButton("Exportar a PDF", icon=ft.icons.PICTURE_AS_PDF, on_click=lambda _: self._generar_reporte("pdf")),
            ],
            spacing=20,
            alignment=ft.MainAxisAlignment.CENTER
        )

        # --- Layout Final ---
        return ft.Column(
            controls=[
                ft.Text("Reportes Financieros", size=28, weight=ft.FontWeight.BOLD),
                ft.Divider(height=20),
                ft.Text("Distribución Mensual", size=20, weight=ft.FontWeight.BOLD),
                pie_charts_row,
                ft.Divider(height=30),
                ft.Text("Evolución Mensual (Últimos 6 Meses)", size=20, weight=ft.FontWeight.BOLD),
                chart_container,
                ft.Divider(height=30),
                ft.Text("Generar Reportes del Mes Actual", size=20, weight=ft.FontWeight.BOLD),
                export_buttons,
            ],
            spacing=15,
            expand=True,
            scroll=ft.ScrollMode.AUTO,
        )