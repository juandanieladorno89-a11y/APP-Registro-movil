import flet as ft
import asyncio  # <-- Importante para la concurrencia
from controllers.report_controller import ReportController
from datetime import datetime

class HistoryView(ft.Column):
    def __init__(self, page: ft.Page, correo_tecnico, nombre_real):
        super().__init__()
        self.expand = True
        self.correo = correo_tecnico
        self.nombre_real = nombre_real
        self.scroll = ft.ScrollMode.AUTO
        
        # Contenedor para la lista de reportes
        self.lista_reportes = ft.Column(spacing=10)
        
        # Campo de búsqueda
        self.txt_buscar = ft.TextField(
            hint_text="Buscar por No. de Serie o Modelo...",
            prefix_icon=ft.Icons.SEARCH,
            border_radius=20,
            bgcolor="#F3F4F6",
            border_color=ft.Colors.TRANSPARENT,
            content_padding=15,
            on_change=self.filtrar_reportes
        )
        
        # Barra superior
        appbar = ft.Container(
            content=ft.Row([
                ft.IconButton(icon=ft.Icons.ARROW_BACK, on_click=self.regresar),
                ft.Text("Historial de Reportes", size=20, weight=ft.FontWeight.BOLD),
            ]),
            padding=10
        )

        self.controls = [
            appbar,
            self.txt_buscar,
            ft.Container(height=10),
            self.lista_reportes
        ]
        self.padding = 15

    # did_mount se ejecuta justo cuando la vista ya está en pantalla
    def did_mount(self):
        self.page.run_task(self.cargar_reportes_async)

    async def cargar_reportes_async(self, filtro=""):
        self.lista_reportes.controls.clear()
        
        # Ejecutamos la consulta a la BD en un hilo separado para no bloquear la UI
        reportes = await asyncio.to_thread(
            ReportController.obtener_historial, self.correo, filtro
        )
        
        if not reportes:
            self.lista_reportes.controls.append(
                ft.Text("No hay reportes guardados aún.", color=ft.Colors.GREY_500, text_align=ft.TextAlign.CENTER)
            )
        else:
            for r in reportes:
                # Formatear la fecha
                fecha_str = r["fecha_hora"].split(" ")[0] if r["fecha_hora"] else "--"
                try:
                    fecha_obj = datetime.strptime(fecha_str, "%Y-%m-%d")
                    fecha_formateada = fecha_obj.strftime("%d/%m/%Y")
                except:
                    fecha_formateada = fecha_str

                # Icono según el tipo de equipo
                icono = ft.Icons.LAPTOP if r["tipo_equipo"] == "Laptop" else ft.Icons.SMARTPHONE
                
                # Tarjeta del reporte
                tarjeta = ft.Container(
                    content=ft.Row([
                        ft.Container(
                            content=ft.Icon(icono, color="black"),
                            bgcolor="#F3F4F6",
                            shape=ft.BoxShape.CIRCLE,
                            padding=10
                        ),
                        ft.Column([
                            ft.Text(r["id_reporte"], weight=ft.FontWeight.BOLD, size=14),
                            ft.Text(r["marca_modelo"], size=13, color=ft.Colors.BLACK),
                            ft.Text(f"Lat: {r['latitud']:.4f}, Long: {r['longitud']:.4f}", size=11, color=ft.Colors.GREY_600)
                        ], spacing=2, expand=True),
                        ft.Column([
                            ft.Text(fecha_formateada, size=12, color=ft.Colors.GREY_500),
                            ft.Icon(ft.Icons.CHEVRON_RIGHT, color=ft.Colors.GREY_400)
                        ], horizontal_alignment=ft.CrossAxisAlignment.END)
                    ]),
                    bgcolor="white",
                    border=ft.Border.all(1, ft.Colors.GREY_200),
                    border_radius=15,
                    padding=15,
                    on_click=lambda e, id_r=r["id_reporte"]: self.ir_al_detalle(id_r)
                )
                self.lista_reportes.controls.append(tarjeta)
        
        # Actualizamos la vista al final
        self.lista_reportes.update()

    def filtrar_reportes(self, e):
        # Para el filtro también usamos la tarea asíncrona
        self.page.run_task(self.cargar_reportes_async, self.txt_buscar.value)

    def ir_al_detalle(self, id_reporte):
        from views.report_detail_view import ReportDetailView
        self.page.controls.clear()
        self.page.add(ReportDetailView(self.page, self.correo, self.nombre_real, id_reporte))

    def regresar(self, e):
        from views.dashboard_view import DashboardView
        self.page.controls.clear()
        self.page.add(DashboardView(self.page, self.correo, self.nombre_real))