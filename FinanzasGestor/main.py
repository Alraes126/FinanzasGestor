import sys
import os
import flet as ft

# Configurar path para imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from controllers.finanzas_controller import FinanzasController
from views.dashboard_view import DashboardView
from views.transacciones_view import TransaccionesView
from views.categorias_view import CategoriasView
from views.reportes_view import ReportesView

def main(page: ft.Page):
    # --- CONFIGURACIÓN DE LA PÁGINA ---
    page.title = "Gestor de Finanzas Personales"
    page.theme_mode = ft.ThemeMode.LIGHT # Tema inicial
    
    # No establecer tamaño de ventana fijo para permitir la adaptabilidad móvil
    if page.platform not in ["android", "ios"]:
        page.window_width = 1280
        page.window_height = 800
        page.window_min_width = 900
        page.window_min_height = 600

    # --- CONTROLADOR ---
    try:
        controller = FinanzasController()
    except Exception as e:
        page.add(ft.Text(f"Error fatal al iniciar el controlador: {e}", size=18, color=ft.colors.RED))
        return

    # --- VISTAS ---
    views = {
        "dashboard": DashboardView(controller, page),
        "transacciones": TransaccionesView(controller, page),
        "categorias": CategoriasView(controller, page),
        "reportes": ReportesView(controller, page),
    }

    # --- CONTENEDOR PRINCIPAL DE LA VISTA ---
    main_content_area = ft.Container(
        content=views["dashboard"].build(),
        expand=True,
        padding=ft.padding.only(left=20, right=20, top=10, bottom=10),
    )

    # --- navbar ---
    def navigate(e):
        selected_index = e.control.selected_index
        view_name = ""
        if selected_index == 0:
            view_name = "dashboard"
        elif selected_index == 1:
            view_name = "transacciones"
        elif selected_index == 2:
            view_name = "categorias"
        elif selected_index == 3:
            view_name = "reportes"
        
        main_content_area.content = views[view_name].build()
        page.update()

    # --- FUNCIÓN PARA CAMBIAR TEMA ---
    def toggle_theme(e):
        page.theme_mode = "light" if page.theme_mode == "dark" else "dark"
        theme_button.icon = ft.icons.SUNNY if page.theme_mode == "light" else ft.icons.DARK_MODE
        page.update()

    theme_button = ft.IconButton(
        icon=ft.icons.SUNNY if page.theme_mode == "light" else ft.icons.DARK_MODE,
        on_click=toggle_theme,
        tooltip="Cambiar Tema"
    )

    # --- DEFINICIÓN DE DESTINOS (común para ambos menús) ---
    navigation_destinations = [
        ft.NavigationRailDestination(
            icon=ft.icons.DASHBOARD_OUTLINED,
            selected_icon=ft.icons.DASHBOARD,
            label="Dashboard",
        ),
        ft.NavigationRailDestination(
            icon=ft.icons.ADD_CARD_OUTLINED,
            selected_icon=ft.icons.ADD_CARD,
            label="Transacciones",
        ),
        ft.NavigationRailDestination(
            icon=ft.icons.CATEGORY_OUTLINED,
            selected_icon=ft.icons.CATEGORY,
            label="Categorías",
        ),
        ft.NavigationRailDestination(
            icon_content=ft.Icon(ft.icons.ASSESSMENT_OUTLINED),
            selected_icon_content=ft.Icon(ft.icons.ASSESSMENT),
            label="Reportes",
        ),
    ]

    # --- LAYOUT ADAPTABLE ---
    page.clean() # Limpiar la página antes de agregar el layout correcto

    # Layout para Mó
    if page.platform in ["android", "ios"]:
        page.navigation_bar = ft.NavigationBar(
            destinations=navigation_destinations,
            selected_index=0,
            on_change=navigate
        )
        # Para móvil, añadimos el botón de tema a la AppBar si existe, o creamos una simple
        page.appbar = ft.AppBar(
            title=ft.Text("Gestor de Finanzas"),
            actions=[theme_button]
        )
        page.add(main_content_area)
    
    # Layout para Escritorio
    else:
        page.appbar = ft.AppBar(
            title=ft.Text("Gestor de Finanzas Personales"),
            actions=[theme_button]
        )
        navigation_rail = ft.NavigationRail(
            selected_index=0,
            label_type=ft.NavigationRailLabelType.ALL,
            min_width=100,
            min_extended_width=200,
            leading=ft.Row(
                [
                    ft.Image(src="icon.png", width=32, height=32),
                    ft.Text("FINANZAS", weight=ft.FontWeight.BOLD)
                ],
                spacing=10,
                alignment=ft.MainAxisAlignment.CENTER
            ),
            group_alignment=-0.9,
            destinations=navigation_destinations,
            on_change=navigate,
        )
        page.add(
            ft.Row(
                [
                    navigation_rail,
                    ft.VerticalDivider(width=1),
                    main_content_area,
                ],
                expand=True,
            )
        )
    
    page.update()

if __name__ == "__main__":
    print("Iniciando Gestor de Finanzas...")
    print(f"Python: {sys.version}")
    ft.app(
        target=main,
        view=ft.AppView.FLET_APP,
        assets_dir="assets"
    )