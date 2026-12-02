import flet as ft
from controllers.report_controller import ReportController

class DashboardView(ft.Column):
    # Ahora recibe el nombre_real como parámetro
    def __init__(self, page: ft.Page, correo_tecnico, nombre_real):
        super().__init__()
        self.expand = True
        self.correo = correo_tecnico
        self.nombre_real = nombre_real
        
        # Usamos el nombre que nos pasaron
        primer_nombre = self.nombre_real.split()[0] if self.nombre_real else "Técnico"
        
        # Obtener cantidad de reportes hoy
        cantidad_reportes = ReportController.contar_reportes_hoy(self.correo)

        # --- ELEMENTOS DE LA PANTALLA ---
        
        # 1. Barra superior (Técnico y Cerrar Sesión)
        barra_superior = ft.Container(
            content=ft.Row(
                [
                    ft.Row([
                        ft.CircleAvatar(content=ft.Text(primer_nombre[0].upper()), bgcolor=ft.Colors.GREY_300),
                        ft.Column([
                            ft.Text(f"Ing. {self.nombre_real}", weight=ft.FontWeight.BOLD, size=14),
                            ft.Text("Técnico de Campo", size=12, color=ft.Colors.GREY_600)
                        ], spacing=0)
                    ]),
                    ft.TextButton("Cerrar Sesión", icon=ft.Icons.LOGOUT, on_click=self.cerrar_sesion)
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN
            ),
            padding=10
        )

        # 2. Título de Bienvenida
        bienvenida = ft.Column([
            ft.Text(f"Buen día, {primer_nombre}", size=28, weight=ft.FontWeight.BOLD),
            ft.Text("Panel de Control", size=16, color=ft.Colors.GREY_600)
        ], spacing=2)

        # 3. Tarjeta de Reportes (Gris)
        tarjeta_reportes = ft.Container(
            content=ft.Row([
                ft.Text(str(cantidad_reportes), size=40, weight=ft.FontWeight.BOLD),
                ft.Column([
                    ft.Text("Reportes registrados hoy", weight=ft.FontWeight.BOLD, size=14),
                    ft.Text("Jornada de mantenimiento activa", size=12, color=ft.Colors.GREY_600)
                ], spacing=0),
                ft.Icon(ft.Icons.CALENDAR_TODAY, color=ft.Colors.GREY_600)
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            bgcolor="#F3F4F6",
            padding=20,
            border_radius=15
        )

        # 4. Sección de Acciones
        label_acciones = ft.Text("ACCIONES DISPONIBLES", size=12, weight=ft.FontWeight.BOLD, color=ft.Colors.GREY_500)

        # Botón Nuevo Reporte (Negro)
        btn_nuevo_reporte = ft.Container(
            content=ft.Column([
                ft.Row([
                    ft.Container(
                        content=ft.Icon(ft.Icons.ADD, color="black"),
                        bgcolor="white",
                        shape=ft.BoxShape.CIRCLE,
                        padding=10
                    ),
                    ft.Icon(ft.Icons.CHEVRON_RIGHT, color="white")
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                ft.Text("Nuevo Reporte de Mantenimiento", color="white", weight=ft.FontWeight.BOLD, size=16),
                ft.Text("Registrar equipo, fotos y firma", color=ft.Colors.GREY_400, size=12)
            ]),
            bgcolor="#1E1E1E",
            padding=20,
            border_radius=15,
            on_click=self.ir_a_nuevo_reporte
        )

        # Botón Historial (Blanco)
        btn_historial = ft.Container(
            content=ft.Column([
                ft.Row([
                    ft.Container(
                        content=ft.Icon(ft.Icons.LIST, color="black"),
                        bgcolor="#F3F4F6",
                        shape=ft.BoxShape.CIRCLE,
                        padding=10
                    ),
                    ft.Icon(ft.Icons.CHEVRON_RIGHT, color="black")
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                ft.Text("Ver Historial de Reportes", color="black", weight=ft.FontWeight.BOLD, size=16),
                ft.Text("Consultar reportes guardados", color=ft.Colors.GREY_600, size=12)
            ]),
            bgcolor="white",
            border=ft.Border.all(1, ft.Colors.GREY_300),
            padding=20,
            border_radius=15,
            on_click=self.ir_al_historial
        )

        # --- AGREGAR TODO ---
        self.controls = [
            barra_superior,
            ft.Divider(height=1, color=ft.Colors.TRANSPARENT),
            bienvenida,
            ft.Container(height=10),
            tarjeta_reportes,
            ft.Container(height=20),
            label_acciones,
            ft.Container(height=10),
            btn_nuevo_reporte,
            ft.Container(height=15),
            btn_historial
        ]
        self.padding = 20

    def ir_a_nuevo_reporte(self, e):
        from views.report_form_view import ReportFormView
        self.page.controls.clear()
        # Le pasamos el nombre también al formulario por si acaso
        self.page.add(ReportFormView(self.page, self.correo, self.nombre_real))


    def ir_al_historial(self, e):
        from views.history_view import HistoryView
        self.page.controls.clear()
        self.page.add(HistoryView(self.page, self.correo, self.nombre_real))

    def cerrar_sesion(self, e):
        from views.login_view import LoginView
        self.page.controls.clear()
        self.page.add(LoginView(self.page))