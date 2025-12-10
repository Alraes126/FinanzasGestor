import flet as ft
from datetime import datetime

class DashboardView:
    def __init__(self, controller, page: ft.Page):
        self.controller = controller
        self.page = page
        self.saldo_total = 0.0
        self.resumen_mensual = {}
        self.historial_mensual = []

    def build(self) -> ft.Column:
        """Construye la vista del dashboard"""

        # Obtener datos
        self.saldo_total = self.controller.obtener_balance_total()
        self.resumen_mensual = self.controller.obtener_resumen_mensual()
        self.historial_mensual = self.controller.obtener_historial_mensual(meses=6)

        # Crear componentes
        saldo_card = self._crear_saldo_card()
        ingresos_card = self._crear_ingresos_card()
        gastos_card = self._crear_gastos_card()

        # Crear grid de cards
        cards_grid = ft.ResponsiveRow(
            controls=[
                ft.Container(
                    content=saldo_card,
                    col={"xs": 12, "md": 4}
                ),
                ft.Container(
                    content=ingresos_card,
                    col={"xs": 12, "md": 4}
                ),
                ft.Container(
                    content=gastos_card,
                    col={"xs": 12, "md": 4}
                ),
            ],
            spacing=20,
            run_spacing=20
        )

        # Gráfico de tendencias
        trend_chart = self._crear_trend_chart()

        # Tabla de transacciones
        transacciones_table = self._crear_tabla_transacciones()

        # Layout principal
        return ft.Column(
            controls=[
                ft.Text("Dashboard de Finanzas", size=28, weight=ft.FontWeight.BOLD),
                ft.Divider(height=20),
                cards_grid,
                ft.Divider(height=30),
                ft.Text("Tendencia Mensual (Últimos 6 Meses)", size=20, weight=ft.FontWeight.BOLD),
                trend_chart,
                ft.Divider(height=30),
                ft.Text("Últimas Transacciones", size=20, weight=ft.FontWeight.BOLD),
                transacciones_table,
                ft.ElevatedButton(
                    "Actualizar",
                    icon=ft.icons.REFRESH,
                    on_click=self._actualizar_dashboard
                )
            ],
            spacing=20,
            scroll=ft.ScrollMode.AUTO,
        )

    def _crear_saldo_card(self) -> ft.Card:
        """Crea card de saldo total"""
        color = ft.colors.GREEN if self.saldo_total >= 0 else ft.colors.RED
        return ft.Card(
            content=ft.Container(
                content=ft.Column([
                    ft.Text("Saldo Total", size=16, weight=ft.FontWeight.BOLD),
                    ft.Text(f"${self.saldo_total:,.2f}",
                           size=32,
                           weight=ft.FontWeight.BOLD,
                           color=color),
                    ft.Text("Total acumulado", size=12, color=ft.colors.GREY_600),
                ]),
                padding=20,
                alignment=ft.alignment.center,
            ),
            elevation=8,
        )

    def _crear_ingresos_card(self) -> ft.Card:
        """Crea card de ingresos mensuales"""
        ingresos = self.resumen_mensual.get('ingresos', 0.0)
        return ft.Card(
            content=ft.Container(
                content=ft.Column([
                    ft.Text("Ingresos", size=16, weight=ft.FontWeight.BOLD),
                    ft.Text(f"+${ingresos:,.2f}",
                           size=28,
                           weight=ft.FontWeight.BOLD,
                           color=ft.colors.GREEN),
                    ft.Text("Este mes", size=12, color=ft.colors.GREY_600),
                ]),
                padding=20,
                alignment=ft.alignment.center,
            ),
            elevation=5,
        )

    def _crear_gastos_card(self) -> ft.Card:
        """Crea card de gastos mensuales"""
        gastos = self.resumen_mensual.get('gastos', 0.0)
        return ft.Card(
            content=ft.Container(
                content=ft.Column([
                    ft.Text("Gastos", size=16, weight=ft.FontWeight.BOLD),
                    ft.Text(f"-${gastos:,.2f}",
                           size=28,
                           weight=ft.FontWeight.BOLD,
                           color=ft.colors.RED),
                    ft.Text("Este mes", size=12, color=ft.colors.GREY_600),
                ]),
                padding=20,
                alignment=ft.alignment.center,
            ),
            elevation=5,
        )

    def _crear_trend_chart(self) -> ft.Container:
        """Crea un gráfico de barras para la tendencia mensual."""
        bar_groups = []
        max_value = 0
        for i, data in enumerate(self.historial_mensual):
            ingresos = data.get('ingresos', 0)
            gastos = data.get('gastos', 0)
            max_value = max(max_value, ingresos, gastos)
            bar_groups.append(
                ft.BarChartGroup(
                    x=i,
                    bar_rods=[
                        ft.BarChartRod(from_y=0, to_y=ingresos, width=15, color=ft.colors.GREEN, tooltip=f"Ingresos: ${ingresos:,.2f}"),
                        ft.BarChartRod(from_y=0, to_y=gastos, width=15, color=ft.colors.RED, tooltip=f"Gastos: ${gastos:,.2f}"),
                    ]
                )
            )

        chart = ft.BarChart(
            bar_groups=bar_groups,
            bottom_axis=ft.ChartAxis(
                labels=[ft.ChartAxisLabel(value=i, label=ft.Text(data['mes'], size=10)) for i, data in enumerate(self.historial_mensual)],
            ),
            left_axis=ft.ChartAxis(
                labels_size=40,
                title=ft.Text("Monto ($)"),
                title_size=14,
            ),
            expand=True,
            tooltip_bgcolor=ft.colors.with_opacity(0.5, ft.colors.GREY_300),
        )
        
        return ft.Container(
            content=chart,
            padding=20,
            border=ft.border.all(1, ft.colors.OUTLINE),
            border_radius=10,
            height=400,
        )

    def _crear_tabla_transacciones(self) -> ft.DataTable:
        """Crea tabla de transacciones recientes"""
        transacciones = self.controller.obtener_transacciones(limite=10)

        # Crear filas
        rows = []
        for t in transacciones:
            rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(t['fecha'])),
                        ft.DataCell(ft.Text(t['categoria_nombre'])),
                        ft.DataCell(ft.Text(t['descripcion'][:30] + "..." if len(t['descripcion']) > 30 else t['descripcion'])),
                        ft.DataCell(
                            ft.Text(
                                f"+${t['monto']:,.2f}" if t['tipo'] == 'INGRESO' else f"-${abs(t['monto']):,.2f}",
                                color=ft.colors.GREEN if t['tipo'] == 'INGRESO' else ft.colors.RED
                            )
                        ),
                    ]
                )
            )

        return ft.DataTable(
            columns=[
                ft.DataColumn(ft.Text("Fecha")),
                ft.DataColumn(ft.Text("Categoría")),
                ft.DataColumn(ft.Text("Descripción")),
                ft.DataColumn(ft.Text("Monto")),
            ],
            rows=rows,
            horizontal_margin=10,
        )

    def _actualizar_dashboard(self, e):
        """Actualiza los datos del dashboard"""
        # Rebuild the entire dashboard content
        self.page.controls[0].controls[2].content = self.build()
        self.page.update()
        print("🔄 Dashboard actualizado")