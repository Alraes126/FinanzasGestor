import flet as ft
import random

class CategoriasView:
    def __init__(self, controller, page: ft.Page):
        self.controller = controller
        self.page = page
        self.dialog = self._create_dialog()

    def _create_dialog(self):
        """Crea el AlertDialog para agregar/editar categorías."""
        return ft.AlertDialog(
            modal=True,
            title=ft.Text(""),
            content=ft.Column(
                [
                    ft.TextField(label="Nombre"),
                    ft.Dropdown(label="Tipo", options=[ft.dropdown.Option("INGRESO"), ft.dropdown.Option("GASTO")]),
                    ft.TextField(label="Presupuesto Máximo ($)", keyboard_type=ft.KeyboardType.NUMBER, value="0"),
                    ft.TextField(label="Color (Hex)", value="#2196F3"),
                ],
                tight=True,
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=self._close_dialog),
                ft.FilledButton("Guardar", on_click=self._save_category),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )

    def _close_dialog(self, e=None):
        self.dialog.open = False
        self.page.update()

    def _open_dialog(self, category=None):
        """Abre el diálogo para crear o editar una categoría."""
        if category:
            # Modo Edición
            self.dialog.title.value = "Editar Categoría"
            self.dialog.content.controls[0].value = category['nombre']
            self.dialog.content.controls[1].value = category['tipo']
            self.dialog.content.controls[2].value = str(category['presupuesto_maximo'])
            self.dialog.content.controls[3].value = category['color']
            # Guardar el ID para la actualización
            self.dialog.data = category['id']
        else:
            # Modo Creación
            self.dialog.title.value = "Nueva Categoría"
            self.dialog.content.controls[0].value = ""
            self.dialog.content.controls[1].value = "GASTO"
            self.dialog.content.controls[2].value = "0"
            self.dialog.content.controls[3].value = "#2196F3"
            self.dialog.data = None

        self.page.dialog = self.dialog
        self.dialog.open = True
        self.page.update()

    def _save_category(self, e):
        """Lógica para guardar la categoría (crear o actualizar)."""
        cat_id = self.dialog.data
        nombre = self.dialog.content.controls[0].value
        tipo = self.dialog.content.controls[1].value
        presupuesto = float(self.dialog.content.controls[2].value or 0)
        color = self.dialog.content.controls[3].value

        if cat_id: # Actualizar
            success, message = self.controller.actualizar_categoria(cat_id, nombre, tipo, presupuesto, color)
        else: # Crear
            success, message = self.controller.agregar_categoria(nombre, tipo, presupuesto, color)
        
        self._show_snackbar(message, success)
        self._close_dialog()
        self._refresh_view()

    def _delete_category(self, cat_id):
        """Lógica para eliminar una categoría."""
        def confirm_delete(e):
            success, message = self.controller.eliminar_categoria(cat_id)
            self._show_snackbar(message, success)
            self.page.dialog.open = False
            self._refresh_view()



            """XDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDD"""
        confirmation_dialog = ft.AlertDialog(
            title=ft.Text("Confirmar Eliminación"),
            content=ft.Text("¿Estás seguro de que quieres eliminar esta categoría?"),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: setattr(self.page.dialog, 'open', False) or self.page.update()),
                ft.FilledButton("Eliminar", on_click=confirm_delete),
            ],
            modal=True
        )
        self.page.dialog = confirmation_dialog
        confirmation_dialog.open = True
        self.page.update()

    def _show_snackbar(self, message, success):
        self.page.snack_bar = ft.SnackBar(
            ft.Text(message),
            bgcolor=ft.colors.GREEN if success else ft.colors.RED
        )
        self.page.snack_bar.open = True
        self.page.update()

    def _refresh_view(self, e=None):
        """Recarga el contenido de la vista principal de la página."""
        self.page.controls[0].controls[2].content = self.build()
        self.page.update()

    def build(self) -> ft.Column:
        """Construye la vista de categorías."""
        gastos_data = self.controller.obtener_gastos_por_categoria()
        resumen_data = self.controller.obtener_resumen_por_categoria()
        
        total_gastos = sum(item['total'] for item in gastos_data)

        # ---  Gráfico ---
        chart_controls = []
        if gastos_data:
            pie_sections = []
            if total_gastos > 0:
                for item in gastos_data:
                    porcentaje = (item['total'] / total_gastos) * 100
                    pie_sections.append(
                        ft.PieChartSection(
                            value=item['total'],
                            title=f"{porcentaje:.1f}%",
                            color=item['color'],
                            radius=80,
                            title_style=ft.TextStyle(size=12, color=ft.colors.WHITE, weight=ft.FontWeight.BOLD),
                        )
                    )
            
            pie_chart = ft.PieChart(
                sections=pie_sections if pie_sections else [ft.PieChartSection(1, color=ft.colors.GREY)],
                center_space_radius=40,
                sections_space=2,
            )

            legend_items = [
                ft.Row([
                    ft.Container(width=20, height=20, bgcolor=item['color'], border_radius=5),
                    ft.Text(f"{item['nombre']}: ${item['total']:,.2f}")
                ]) for item in gastos_data
            ]
            
            chart_column = ft.Column(
                [ft.Text("Gastos del Mes por Categoría", weight=ft.FontWeight.BOLD), pie_chart],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=20
            )
            legend_column = ft.Column(legend_items, spacing=5, alignment=ft.MainAxisAlignment.CENTER)

            chart_controls.extend([chart_column, legend_column])
        else:
            chart_controls.append(ft.Text("No hay gastos registrados este mes para mostrar el gráfico."))

        # --- Lista de Categorías ---
        list_items = []
        for cat in resumen_data:
            balance = cat['ingresos'] - cat['gastos']
            balance_color = ft.colors.GREEN if balance >= 0 else ft.colors.RED
            list_items.append(
                ft.ListTile(
                    leading=ft.Icon(ft.icons.CIRCLE, color=cat['color']),
                    title=ft.Text(cat['nombre'], weight=ft.FontWeight.BOLD),
                    subtitle=ft.Text(f"Presupuesto: ${cat['presupuesto_maximo']:,.2f} | Ingresos: ${cat['ingresos']:,.2f} | Gastos: ${cat['gastos']:,.2f}"),
                    trailing=ft.Row([
                        ft.Text(f"${balance:,.2f}", color=balance_color, weight=ft.FontWeight.BOLD),
                        ft.IconButton(ft.icons.EDIT, on_click=lambda e, c=cat: self._open_dialog(c), tooltip="Editar"),
                        ft.IconButton(ft.icons.DELETE, on_click=lambda e, c_id=cat['id']: self._delete_category(c_id), tooltip="Eliminar"),
                    ], spacing=5, tight=True)
                )
            )

        category_list = ft.ListView(controls=list_items, expand=True, spacing=5)

        # --- Layout Final ---
        return ft.Column(
            controls=[
                ft.Row(
                    [
                        ft.Text("Gestión de Categorías", size=28, weight=ft.FontWeight.BOLD),
                        ft.IconButton(ft.icons.ADD_CIRCLE, on_click=lambda e: self._open_dialog(), tooltip="Nueva Categoría"),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                ),
                ft.Divider(height=20),
                *chart_controls,
                ft.Divider(height=20),
                ft.Text("Listado de Categorías", size=20, weight=ft.FontWeight.BOLD),
                category_list,
            ],
            spacing=15,
            expand=True,
            scroll=ft.ScrollMode.AUTO,
        )