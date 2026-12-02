import flet as ft
import flet.canvas as cv
import flet_geolocator as fg
import flet_permission_handler as fph
import uuid
import os
import shutil
import asyncio
import traceback
from datetime import datetime
from models.equipo import Equipo
from models.reporte import ReporteMantenimiento
from controllers.report_controller import ReportController
from services.crypto_service import generar_hash_sha256

# --- CLASE PARA LA FIRMA DIGITAL ---
class PanelFirma(ft.GestureDetector):
    def __init__(self, ancho=340, alto=240):
        super().__init__()
        self.puntos = []
        self.lineas = []  # guarda cada línea (x1, y1, x2, y2) para poder mostrar la vista previa

        self.canvas = cv.Canvas(width=ancho, height=alto)

        self.content = ft.Container(
            content=self.canvas,
            bgcolor="#F3F4F6",
            border=ft.Border.all(1, ft.Colors.GREY_400),
            border_radius=8,
            width=ancho,
            height=alto,
        )

        self.on_pan_start = self.iniciar_trazo
        self.on_pan_update = self.actualizar_trazo

    def iniciar_trazo(self, e: ft.DragStartEvent):
        # Cada trazo nuevo empieza limpio (evita que se una con el trazo anterior)
        self.puntos = [(e.local_position.x, e.local_position.y)]

    def actualizar_trazo(self, e: ft.DragUpdateEvent):
        self.puntos.append((e.local_position.x, e.local_position.y))

        if len(self.puntos) >= 2:
            p_anterior = self.puntos[-2]
            p_actual = self.puntos[-1]

            self.lineas.append((p_anterior[0], p_anterior[1], p_actual[0], p_actual[1]))
            self.canvas.shapes.append(
                cv.Line(
                    x1=p_anterior[0], y1=p_anterior[1],
                    x2=p_actual[0], y2=p_actual[1],
                    paint=ft.Paint(stroke_width=4, color=ft.Colors.BLACK)
                )
            )
            self.canvas.update()

    def limpiar(self):
        self.puntos.clear()
        self.lineas.clear()
        self.canvas.shapes.clear()
        self.canvas.update()

# --- VISTA DEL FORMULARIO ---
class ReportFormView(ft.Column):
    def __init__(self, page: ft.Page, correo_tecnico, nombre_real="Técnico"):
        super().__init__()
        self.expand = True
        self.correo = correo_tecnico
        self.nombre_real = nombre_real
        self.scroll = ft.ScrollMode.AUTO
        
        self.latitud = 0.0
        self.longitud = 0.0
        self.foto_antes_path = ""
        self.foto_despues_path = ""

        # Firma: aquí se guarda la firma ya aceptada y su vista previa
        self.lineas_firma = []
        self.canvas_preview = cv.Canvas(width=170, height=120)

        self.geolocator = fg.Geolocator(
            configuration=fg.GeolocatorConfiguration(
                accuracy=fg.GeolocatorPositionAccuracy.HIGH
            )
        )

        # Barra superior
        appbar = ft.Container(
            content=ft.Row([
                ft.IconButton(icon=ft.Icons.ARROW_BACK, on_click=self.regresar),
                ft.Text("Nuevo Reporte", size=20, weight=ft.FontWeight.BOLD),
                ft.Text("MODO FLET / PYTHON", color=ft.Colors.BLUE_600, size=12, weight=ft.FontWeight.BOLD)
            ]),
            padding=10
        )

        # 1. DATOS DEL EQUIPO
        seccion1 = ft.Text(" 1  DATOS DEL EQUIPO", weight=ft.FontWeight.BOLD, bgcolor="#E5E7EB", width=800)
        
        self.dropdown_tipo = ft.Dropdown(
            label="Tipo de Equipo",
            hint_text="Celular / Laptop",
            options=[ft.dropdown.Option("Celular"), ft.dropdown.Option("Laptop")],
            border_radius=8
        )
        self.txt_marca = ft.TextField(label="Marca y Modelo", hint_text="Ej. Lenovo ThinkPad T14", border_radius=8)
        self.txt_serie = ft.TextField(label="Número de Serie / IMEI", hint_text="Ej. S/N: MXL1234567", border_radius=8)
        self.txt_diagnostico = ft.TextField(label="Diagnóstico Inicial / Motivo de Revisión", hint_text="Escriba los detalles de la falla aquí...", multiline=True, min_lines=3, border_radius=8)

        # 2. LOCALIZACIÓN GPS
        seccion2 = ft.Text(" 2  LOCALIZACIÓN (GPS)", weight=ft.FontWeight.BOLD, bgcolor="#E5E7EB", width=800)
        self.lbl_gps = ft.Text("Latitud: --, Longitud: --", color=ft.Colors.GREY_600)
        
        async def btn_gps_click(e):
            await self.obtener_gps(e)

        btn_gps = ft.Container(
            content=ft.Row([
                ft.Icon(ft.Icons.LOCATION_ON, color="red", size=16), 
                ft.Text("Obtener Ubicación Actual", weight=ft.FontWeight.BOLD)
            ], alignment=ft.MainAxisAlignment.CENTER), 
            border=ft.Border.all(1, ft.Colors.GREY_300),
            border_radius=8, 
            padding=15, 
            on_click=btn_gps_click
        )

        # 3. EVIDENCIA FOTOGRÁFICA
        seccion3 = ft.Text(" 3  EVIDENCIA FOTOGRÁFICA", weight=ft.FontWeight.BOLD, bgcolor="#E5E7EB", width=800)

        self.preview_antes = ft.Container(
            content=ft.Icon(ft.Icons.IMAGE, size=40, color=ft.Colors.GREY_400), 
            border=ft.Border.all(1, ft.Colors.GREY_300),
            border_radius=8, 
            height=100, 
            width=150,
            alignment=ft.Alignment.CENTER, 
        )
        self.preview_despues = ft.Container(
            content=ft.Icon(ft.Icons.IMAGE, size=40, color=ft.Colors.GREY_400), 
            border=ft.Border.all(1, ft.Colors.GREY_300),
            border_radius=8, 
            height=100, 
            width=150,
            alignment=ft.Alignment.CENTER, 
        )
        
        fotos_row = ft.Row([self.preview_antes, self.preview_despues], spacing=10)
        
        async def btn_antes_click(e):
            await self.tomar_foto("antes")
            
        async def btn_despues_click(e):
            await self.tomar_foto("despues")

        btn_antes = ft.OutlinedButton(
            content=ft.Text("📸 Foto ANTES"), 
            expand=True,
            on_click=btn_antes_click
        )
        btn_despues = ft.OutlinedButton(
            content=ft.Text("📸 Foto DESPUÉS"), 
            expand=True,
            on_click=btn_despues_click
        )
        botones_fotos_row = ft.Row([btn_antes, btn_despues], spacing=10)

        # 4. FIRMA Y VALIDACIÓN
        seccion4 = ft.Text(" 4  FIRMA Y VALIDACIÓN", weight=ft.FontWeight.BOLD, bgcolor="#E5E7EB", width=800)

        # Vista previa de la firma (no se desliza nada aquí, la firma se hace en pantalla completa)
        caja_firma = ft.Container(
            content=self.canvas_preview,
            bgcolor="#F3F4F6",
            border=ft.Border.all(1, ft.Colors.GREY_400),
            border_radius=8,
            width=170,
            height=120,
        )

        btn_firmar = ft.Button(
            content=ft.Text("✍️ Firmar"),
            on_click=self.abrir_firma
        )

        btn_limpiar_firma = ft.OutlinedButton(
            content=ft.Text("Limpiar Firma"), 
            icon=ft.Icons.DELETE,
            on_click=self.limpiar_firma
        )

        fila_firma = ft.Row(
            [caja_firma, ft.Column([btn_firmar, btn_limpiar_firma], spacing=10)],
            spacing=15
        )
        
        self.chk_declaracion = ft.Checkbox(label="Declaro que el reporte es oficial y verídico")
        
        btn_guardar = ft.Button(
            content=ft.Text("🔒 Guardar y Firmar Reporte", color="white", weight=ft.FontWeight.BOLD),
            bgcolor="#1E1E1E",
            width=800,
            height=50,
            on_click=self.guardar_reporte
        )

        nota_final = ft.Text(
            "Asegúrese de haber completado todos los campos obligatorios (*)\nantes de proceder.",
            text_align=ft.TextAlign.CENTER, size=12, color=ft.Colors.GREY_600
        )

        contenido = [
            appbar, seccion1, self.dropdown_tipo, self.txt_marca, self.txt_serie, self.txt_diagnostico,
            seccion2, btn_gps, ft.Container(content=self.lbl_gps, bgcolor="#F3F4F6", padding=10, border_radius=8),
            seccion3, fotos_row, botones_fotos_row,
            seccion4, ft.Text("Firma Digital:", weight=ft.FontWeight.BOLD), fila_firma,
            self.chk_declaracion, btn_guardar, nota_final, ft.Container(height=30)
        ]

        self.controls = [ft.SafeArea(content=ft.Column(contenido), expand=True)]
        self.padding = 15

    def did_mount(self):
        self.page.services.append(self.geolocator)

    # --- FIRMA EN PANTALLA COMPLETA (sin scroll de fondo) ---
    def abrir_firma(self, e):
        panel = PanelFirma(ancho=340, alto=240)

        def cerrar():
            if capa in self.page.overlay:
                self.page.overlay.remove(capa)
            self.page.update()

        def aceptar(ev):
            self.lineas_firma = list(panel.lineas)
            self.dibujar_preview()
            cerrar()

        def cancelar(ev):
            cerrar()

        def limpiar(ev):
            panel.limpiar()

        capa = ft.Container(
            bgcolor="white",
            expand=True,
            content=ft.SafeArea(
                expand=True,
                content=ft.Column(
                    [
                        ft.Text("Firme dentro del recuadro", size=18, weight=ft.FontWeight.BOLD),
                        panel,
                        ft.Row(
                            [
                                ft.OutlinedButton(content=ft.Text("Cancelar"), on_click=cancelar),
                                ft.OutlinedButton(content=ft.Text("Limpiar"), on_click=limpiar),
                                ft.Button(content=ft.Text("✅ Aceptar"), on_click=aceptar),
                            ],
                            alignment=ft.MainAxisAlignment.CENTER,
                            spacing=10,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=20,
                    expand=True,
                ),
            ),
        )

        self.page.overlay.append(capa)
        self.page.update()

    def dibujar_preview(self):
        # La vista previa es la mitad de tamaño que el panel de firma (340x240 -> 170x120)
        self.canvas_preview.shapes.clear()
        for x1, y1, x2, y2 in self.lineas_firma:
            self.canvas_preview.shapes.append(
                cv.Line(
                    x1=x1 * 0.5, y1=y1 * 0.5,
                    x2=x2 * 0.5, y2=y2 * 0.5,
                    paint=ft.Paint(stroke_width=2, color=ft.Colors.BLACK)
                )
            )
        self.canvas_preview.update()

    def limpiar_firma(self, e):
        self.lineas_firma = []
        self.dibujar_preview()

    async def obtener_gps(self, e):
        permiso = await self.geolocator.get_permission_status()
        if permiso not in (fg.GeolocatorPermissionStatus.WHILE_IN_USE, fg.GeolocatorPermissionStatus.ALWAYS):
            permiso = await self.geolocator.request_permission()
            if permiso not in (fg.GeolocatorPermissionStatus.WHILE_IN_USE, fg.GeolocatorPermissionStatus.ALWAYS):
                self.lbl_gps.value = "Permiso de ubicación denegado."
                self.lbl_gps.color = ft.Colors.RED_400
                self.lbl_gps.update()
                return
        try:
            posicion = await self.geolocator.get_current_position()
            self.latitud = posicion.latitude
            self.longitud = posicion.longitude
            self.lbl_gps.value = f"Lat: {self.latitud:.6f}, Long: {self.longitud:.6f}"
            self.lbl_gps.color = ft.Colors.BLACK
            self.lbl_gps.update()
        except Exception as ex:
            self.lbl_gps.value = f"Error al obtener GPS: {ex}"
            self.lbl_gps.color = ft.Colors.RED_400
            self.lbl_gps.update()

    # --- FUNCIÓN PARA MOSTRAR ERRORES EN PANTALLA ---
    def mostrar_error(self, mensaje):
        self.page.show_dialog(ft.SnackBar(content=ft.Text(mensaje, color="white"), bgcolor=ft.Colors.RED_400))

    # --- CÁMARA CON VISTA PREVIA Y BOTONES CAPTURAR / CANCELAR ---
    async def _capturar_con_camara(self):
        """Abre la cámara con vista previa y espera a que el usuario presione Capturar o Cancelar."""
        import flet_camera as fc

        camara = fc.Camera(preview_enabled=True, expand=True)
        futuro = asyncio.get_running_loop().create_future()

        def on_capturar(e):
            if not futuro.done():
                futuro.set_result(True)

        def on_cancelar(e):
            if not futuro.done():
                futuro.set_result(False)

        capa = ft.Container(
            bgcolor="black",
            expand=True,
            content=ft.Stack(
                expand=True,
                controls=[
                    camara,
                    ft.Container(
                        bottom=30, left=0, right=0,
                        content=ft.Row(
                            alignment=ft.MainAxisAlignment.SPACE_EVENLY,
                            controls=[
                                ft.Button(content=ft.Text("Cancelar"), on_click=on_cancelar),
                                ft.Button(content=ft.Text("📸 Capturar"), on_click=on_capturar),
                            ],
                        ),
                    ),
                ],
            ),
        )

        self.page.overlay.append(capa)
        self.page.update()

        try:
            camaras = await camara.get_available_cameras()
            if not camaras:
                self.mostrar_error("No se detectó ninguna cámara disponible.")
                return None

            elegida = next(
                (c for c in camaras if c.lens_direction == fc.CameraLensDirection.BACK),
                camaras[0],
            )
            await camara.initialize(
                description=elegida,
                resolution_preset=fc.ResolutionPreset.HIGH
            )

            # Espera a que el usuario toque un botón (ya no se toma sola)
            if await futuro:
                return await camara.take_picture()
            return None
        finally:
            if capa in self.page.overlay:
                self.page.overlay.remove(capa)
            self.page.update()

    async def tomar_foto(self, tipo):
        es_movil = self.page.platform in (ft.PagePlatform.ANDROID, ft.PagePlatform.IOS)
        ruta_original = None

        if es_movil:
            ph = fph.PermissionHandler()
            self.page.services.append(ph)
            self.page.update()
            
            status = await ph.get_status(fph.Permission.CAMERA)
            if status != fph.PermissionStatus.GRANTED:
                status = await ph.request(fph.Permission.CAMERA)
                if status != fph.PermissionStatus.GRANTED:
                    self.mostrar_error("Permiso de cámara denegado.")
                    self.page.services.remove(ph)
                    self.page.update()
                    return
            
            self.page.services.remove(ph)
            self.page.update()

            try:
                foto_bytes = await self._capturar_con_camara()

                if foto_bytes:
                    nombre_temp = f"temp_{uuid.uuid4().hex}.jpg"
                    ruta_temp = os.getenv("FLET_APP_STORAGE_TEMP") or os.getcwd()
                    ruta_original = os.path.join(ruta_temp, nombre_temp)
                    with open(ruta_original, "wb") as f:
                        f.write(foto_bytes)
                else:
                    return  # el usuario canceló o no hubo imagen

            except Exception as ex:
                error_completo = traceback.format_exc()
                print("\n--- ERROR DETALLADO DE CÁMARA ---")
                print(error_completo)
                print("---------------------------------\n")

                def cerrar_dialogo(e):
                    self.page.pop_dialog()  # Flet 1.x

                dlg = ft.AlertDialog(
                    title=ft.Text("Error de Cámara"),
                    content=ft.Text(f"Detalle del error:\n{str(error_completo)[:500]}...", selectable=True),
                    actions=[ft.TextButton("Cerrar", on_click=cerrar_dialogo)]
                )
                self.page.show_dialog(dlg)
                return
        else:
            file_picker = ft.FilePicker()
            self.page.services.append(file_picker)
            self.page.update()
            files = await file_picker.pick_files(allow_multiple=False, allowed_extensions=["png", "jpg", "jpeg"])
            if files:
                ruta_original = files[0].path

        if ruta_original and os.path.exists(ruta_original):
            ruta_base = os.getenv("FLET_APP_STORAGE_DATA") or os.getcwd()
            carpeta_fotos = os.path.join(ruta_base, "fotos_reportes")
            os.makedirs(carpeta_fotos, exist_ok=True)
            
            extension = os.path.splitext(ruta_original)[1] or ".jpg"
            nombre_foto = f"foto_{tipo}_{uuid.uuid4().hex}{extension}"
            ruta_segura = os.path.join(carpeta_fotos, nombre_foto)
            
            shutil.copy2(ruta_original, ruta_segura)
            
            if tipo == "antes":
                self.foto_antes_path = ruta_segura
                self.preview_antes.content = ft.Image(src=ruta_segura, fit=ft.BoxFit.COVER, width=150, height=100)
                self.preview_antes.update()
            else:
                self.foto_despues_path = ruta_segura
                self.preview_despues.content = ft.Image(src=ruta_segura, fit=ft.BoxFit.COVER, width=150, height=100)
                self.preview_despues.update()
            
            self.page.update()

    def regresar(self, e):
        from views.dashboard_view import DashboardView
        self.page.controls.clear()
        self.page.add(DashboardView(self.page, self.correo, self.nombre_real))

    def guardar_reporte(self, e):
        if not self.dropdown_tipo.value or not self.txt_marca.value or not self.txt_serie.value or not self.chk_declaracion.value:
            self.mostrar_error("Faltan campos obligatorios o la declaración no está marcada.")
            return

        equipo = Equipo(tipo_equipo=self.dropdown_tipo.value, marca_modelo=self.txt_marca.value, numero_serie=self.txt_serie.value)
        id_reporte = f"RPT-{datetime.now().strftime('%Y')}-{str(uuid.uuid4())[:5].upper()}"
        nuevo_reporte = ReporteMantenimiento(id_reporte=id_reporte, id_empleado=self.correo, equipo=equipo, notas_diagnostico=self.txt_diagnostico.value)
        
        nuevo_reporte.latitud = self.latitud
        nuevo_reporte.longitud = self.longitud
        nuevo_reporte.foto_antes_path = self.foto_antes_path
        nuevo_reporte.foto_despues_path = self.foto_despues_path
        nuevo_reporte.firma_hash = generar_hash_sha256(f"{id_reporte}{self.correo}{datetime.now()}")

        ReportController.guardar_reporte(nuevo_reporte)
        
        from views.dashboard_view import DashboardView
        self.page.controls.clear()
        self.page.add(DashboardView(self.page, self.correo, self.nombre_real))