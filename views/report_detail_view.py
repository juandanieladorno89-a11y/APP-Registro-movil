import flet as ft
from controllers.report_controller import ReportController

class ReportDetailView(ft.Column):
    def __init__(self, page: ft.Page, correo_tecnico, nombre_real, id_reporte):
        super().__init__()
        self.expand = True
        self.correo = correo_tecnico
        self.nombre_real = nombre_real
        self.id_reporte = id_reporte
        self.scroll = ft.ScrollMode.AUTO
        
        # Obtener los datos de la BD
        reporte = ReportController.obtener_reporte_por_id(self.id_reporte)
        
        if not reporte:
            self.controls = [ft.Text("Error: Reporte no encontrado.")]
            return

        # --- COMPONENTES ---
        
        # Barra superior
        appbar = ft.Container(
            content=ft.Row([
                ft.IconButton(icon=ft.Icons.ARROW_BACK, on_click=self.regresar),
                ft.Text("Detalle del Reporte", size=20, weight=ft.FontWeight.BOLD),
            ]),
            padding=10
        )

        # 1. Banner de Éxito
        banner_exito = ft.Container(
            content=ft.Row([
                ft.Icon(ft.Icons.CHECK_CIRCLE, color="green", size=30),
                ft.Column([
                    ft.Text("Reporte Registrado con Éxito", weight=ft.FontWeight.BOLD, color="green"),
                    ft.Text("Sincronizado con el servidor central", size=12, color="green")
                ], spacing=0)
            ]),
            bgcolor="#DCFCE7",
            padding=15,
            border_radius=10
        )

        # 2. Resumen del Reporte (Cuadro azul)
        fecha_dt = reporte["fecha_hora"]
        
        resumen = ft.Container(
            content=ft.Column([
                ft.Text("RESUMEN DEL REPORTE", weight=ft.FontWeight.BOLD, size=12, color="black"),
                ft.Divider(height=1, color=ft.Colors.BLUE_200),
                ft.Text("EQUIPO", size=10, color=ft.Colors.GREY_600),
                ft.Text(f"{reporte['marca_modelo']} ({reporte['tipo_equipo']})", weight=ft.FontWeight.BOLD, size=14),
                ft.Text("TÉCNICO RESPONSABLE", size=10, color=ft.Colors.GREY_600),
                ft.Text(self.nombre_real, weight=ft.FontWeight.BOLD, size=14),
                ft.Text("FECHA Y HORA", size=10, color=ft.Colors.GREY_600),
                ft.Text(fecha_dt, weight=ft.FontWeight.BOLD, size=14),
                ft.Text("ID REPORTE", size=10, color=ft.Colors.GREY_600),
                ft.Text(reporte['id_reporte'], weight=ft.FontWeight.BOLD, size=14),
            ]),
            border=ft.Border.all(2, ft.Colors.BLUE_400),
            border_radius=10,
            padding=15
        )

        # 3. Ubicación GPS
        ubicacion = ft.Container(
            content=ft.Row([
                ft.Icon(ft.Icons.LOCATION_ON, color="black"),
                ft.Column([
                    ft.Text("Ubicación GPS", weight=ft.FontWeight.BOLD, size=14),
                    ft.Text(f"Lat: {reporte['latitud']}, Long: {reporte['longitud']}", size=12, color=ft.Colors.GREY_600)
                ], spacing=0)
            ]),
            border=ft.Border.all(1, ft.Colors.GREY_200),
            border_radius=10,
            padding=15
        )

        # 4. Registro Fotográfico (CORREGIDO: BoxFit en lugar de ImageFit)
        foto_antes = ft.Container(
            content=ft.Image(src=reporte['foto_antes_path'], fit=ft.BoxFit.COVER) if reporte['foto_antes_path'] else ft.Icon(ft.Icons.CAMERA_ALT, color=ft.Colors.GREY_400),
            border=ft.Border.all(1, ft.Colors.GREY_300),
            border_radius=8, height=100, expand=True, alignment=ft.Alignment.CENTER
        )
        foto_despues = ft.Container(
            content=ft.Image(src=reporte['foto_despues_path'], fit=ft.BoxFit.COVER) if reporte['foto_despues_path'] else ft.Icon(ft.Icons.IMAGE, color=ft.Colors.GREY_400),
            border=ft.Border.all(1, ft.Colors.GREY_300),
            border_radius=8, height=100, expand=True, alignment=ft.Alignment.CENTER
        )
        
        fotos_row = ft.Row([foto_antes, foto_despues], spacing=10)

        # 5. Sello de Seguridad (Hash)
        sello_seguridad = ft.Container(
            content=ft.Column([
                ft.Row([
                    ft.Icon(ft.Icons.SHIELD, size=16, color=ft.Colors.GREY_600),
                    ft.Text("SELLO DE SEGURIDAD", weight=ft.FontWeight.BOLD, size=12, color=ft.Colors.GREY_600)
                ]),
                ft.Text("Hash SHA-256:", size=10, color=ft.Colors.GREY_600),
                ft.Text(reporte['firma_hash'], size=12, weight=ft.FontWeight.BOLD, color="black", selectable=True),
                ft.Text("Este hash garantiza la integridad del reporte", size=10, color=ft.Colors.GREY_500)
            ]),
            bgcolor="#F3F4F6",
            border_radius=10,
            padding=15
        )

        # Botón Volver
        btn_volver = ft.Button(
            content=ft.Text("Volver al Inicio", color="white", weight=ft.FontWeight.BOLD),
            bgcolor="#1E1E1E",
            width=800,
            height=50,
            on_click=self.regresar
        )

        # --- ENSAMBLAR VISTA ---
        self.controls = [
            appbar,
            banner_exito,
            ft.Container(height=10),
            resumen,
            ft.Container(height=10),
            ubicacion,
            ft.Container(height=10),
            ft.Text("REGISTRO FOTOGRÁFICO", weight=ft.FontWeight.BOLD, size=12, color=ft.Colors.GREY_600),
            fotos_row,
            ft.Container(height=10),
            sello_seguridad,
            ft.Container(height=20),
            btn_volver,
            ft.Container(height=30)
        ]
        self.padding = 15

    def regresar(self, e):
        from views.history_view import HistoryView
        self.page.controls.clear()
        self.page.add(HistoryView(self.page, self.correo, self.nombre_real))