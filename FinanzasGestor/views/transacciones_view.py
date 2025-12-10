import flet as ft
from datetime import datetime

class TransaccionesView:
    def __init__(self, controller, page: ft.Page):
        self.controller = controller
        self.page = page
        self.all_categories = []  # To store all categories
        
        # --- Form Controls ---
        self.monto_field = ft.TextField(label="Monto", prefix_text="$", keyboard_type=ft.KeyboardType.NUMBER)
        self.descripcion_field = ft.TextField(label="Descripción", expand=True)
        self.tipo_dropdown_form = ft.Dropdown(
            label="Tipo",
            options=[
                ft.dropdown.Option("GASTO"),
                ft.dropdown.Option("INGRESO"),
            ],
            value="GASTO",
            on_change=self._on_tipo_change
        )
        self.categoria_dropdown_form = ft.Dropdown(label="Categoría")
        
        # Date Picker for Form
        self.fecha_picker_form = ft.DatePicker(
            on_change=self._on_fecha_form_change,
            first_date=datetime(2020, 1, 1),
            last_date=datetime.now(),
        )
        self.page.overlay.append(self.fecha_picker_form)
        self.fecha_button_form = ft.ElevatedButton(
            "Seleccionar Fecha",
            icon=ft.icons.CALENDAR_MONTH,
            on_click=lambda _: self.fecha_picker_form.pick_date(),
        )
        self.fecha_display_form = ft.Text(f"Fecha: {datetime.now().strftime('%Y-%m-%d')}")

        self.save_button = ft.ElevatedButton("Guardar Transacción", on_click=self._guardar_transaccion, icon=ft.icons.SAVE)

        # --- Transaction List ---
        self.transactions_table = ft.DataTable(
            columns=[
                ft.DataColumn(ft.Text("Fecha")),
                ft.DataColumn(ft.Text("Categoría")),
                ft.DataColumn(ft.Text("Descripción")),
                ft.DataColumn(ft.Text("Monto")),
            ],
            rows=[],
            horizontal_margin=10,
            vertical_lines=ft.BorderSide(1, ft.colors.GREY_300),
            horizontal_lines=ft.BorderSide(1, ft.colors.GREY_300),
            sort_column_index=0,
            sort_ascending=False,
        )

    def _on_fecha_form_change(self, e):
        self.fecha_display_form.value = f"Fecha: {self.fecha_picker_form.value.strftime('%Y-%m-%d')}"
        self.page.update()

    def _on_tipo_change(self, e):
        """Actualiza las categorías del formulario cuando cambia el tipo."""
        self._update_form_categories(e.control.value)
        self.page.update()

    def _update_form_categories(self, tipo: str):
        """Filtra y establece las opciones para el dropdown de categorías del formulario."""
        filtered_options = [
            ft.dropdown.Option(key=str(cat['id']), text=cat['nombre'])
            for cat in self.all_categories if cat['tipo'] == tipo
        ]
        self.categoria_dropdown_form.options = filtered_options
        self.categoria_dropdown_form.value = None  # Reset selection
        
    def _guardar_transaccion(self, e):
        """Guarda una nueva transacción y actualiza la lista."""
        try:
            categoria_id_str = self.categoria_dropdown_form.value
            categoria_id = int(categoria_id_str) if categoria_id_str else None

            datos = {
                "monto": self.monto_field.value,
                "tipo": self.tipo_dropdown_form.value,
                "categoria_id": categoria_id,
                "descripcion": self.descripcion_field.value,
                "fecha": self.fecha_picker_form.value.strftime('%Y-%m-%d') if self.fecha_picker_form.value else datetime.now().strftime('%Y-%m-%d')
            }

            success, message, _ = self.controller.agregar_transaccion(datos)

            if success:
                self.page.snack_bar = ft.SnackBar(ft.Text("Transacción guardada exitosamente"), bgcolor=ft.colors.GREEN)
                self.monto_field.value = ""
                self.descripcion_field.value = ""
                self.tipo_dropdown_form.value = "GASTO"
                self._update_form_categories("GASTO")
                self._actualizar_lista_transacciones()
            else:
                self.page.snack_bar = ft.SnackBar(ft.Text(f"Error: {message}"), bgcolor=ft.colors.RED)

            self.page.snack_bar.open = True
            self.page.update()

        except Exception as ex:
            self.page.snack_bar = ft.SnackBar(ft.Text(f"Error inesperado: {ex}"), bgcolor=ft.colors.RED)
            self.page.snack_bar.open = True
            self.page.update()

    def _actualizar_categorias_dropdowns(self):
        """Actualiza la lista de todas las categorías para los dropdowns del formulario."""
        self.all_categories = self.controller.obtener_categorias()

    def _actualizar_lista_transacciones(self):
        """Obtiene y muestra todas las transacciones."""
        transacciones = self.controller.obtener_transacciones(limite=100) # Aumentar límite para ver más historial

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
        self.transactions_table.rows = rows
        self.page.update()

    def build(self) -> ft.Column:
        """Construye la vista de transacciones."""
        self._actualizar_categorias_dropdowns()
        self._update_form_categories("GASTO")
        self._actualizar_lista_transacciones()
        
        return ft.Column(
            controls=[
                ft.Text("Gestión de Transacciones", size=28, weight=ft.FontWeight.BOLD),
                ft.Divider(height=20),
                ft.Text("Agregar Nueva Transacción", size=20, weight=ft.FontWeight.BOLD),
                ft.Row([self.monto_field, self.tipo_dropdown_form, self.categoria_dropdown_form]),
                ft.Row([self.descripcion_field]),
                ft.Row([self.fecha_button_form, self.fecha_display_form], alignment=ft.MainAxisAlignment.START),
                ft.Divider(height=20),
                self.save_button,
                ft.Divider(height=30),
                ft.Container(
                    content=self.transactions_table,
                    expand=True,
                    padding=ft.padding.all(10),
                    border=ft.border.all(1, ft.colors.OUTLINE),
                    border_radius=10,
                )
            ],
            spacing=15,
            expand=True,
            scroll=ft.ScrollMode.AUTO,
        )