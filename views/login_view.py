import flet as ft
from controllers.auth_controller import AuthController

class LoginView(ft.Column):
    def __init__(self, page: ft.Page):
        super().__init__()
        self.expand = True
        self.modo_registro = False  # False = Login, True = Registro
        
        # --- ELEMENTOS ---
        
        # 1. TÍTULO
        self.titulo = ft.Text("SITIOTEC", size=32, weight="bold", color="#2C5F4E")
        
        # 2. LOGO REDONDO
        self.logo = ft.Container(
            content=ft.Image(
                src="logo.png",
                width=160,
                height=160,
                fit=ft.BoxFit.COVER,
            ),
            width=160,
            height=160,
            border_radius=80,
            clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
        )
        
        # 3. SUBTÍTULO Y ESLOGAN
        self.subtitulo = ft.Text("Inicia sesión para continuar", size=14, color=ft.Colors.GREY_700, text_align=ft.TextAlign.CENTER)
        
        self.eslogan_servicio = ft.Text("SERVICIO TÉCNICO", size=12, weight=ft.FontWeight.BOLD, color="#2C5F4E")
        self.eslogan_frase = ft.Text("Tu equipo en buenas manos", size=11, color=ft.Colors.GREY_500, italic=True)
        
        # 4. CAMPOS DE TEXTO
        self.txt_id = ft.TextField(
            label="ID de Empleado", 
            hint_text="Ej. TEC-001",
            border_radius=10,
            width=350
        )
        
        self.txt_nombre = ft.TextField(
            label="Nombre Completo", 
            hint_text="Ej. Juan Pérez",
            border_radius=10,
            width=350,
            visible=False
        )
        
        self.txt_clave = ft.TextField(
            label="Contraseña", 
            password=True, 
            can_reveal_password=True,
            border_radius=10,
            width=350
        )
        
        # 5. BOTONES
        self.btn_accion = ft.Button(
            content=ft.Text("Iniciar Sesión", color="white"),
            bgcolor="#2C5F4E",
            width=350,
            height=50,
            style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=10)),
            on_click=self.procesar_formulario
        )
        
        self.btn_alternar = ft.TextButton(
            content=ft.Text("¿No tienes cuenta? Regístrate aquí", color="#2C5F4E"),
            on_click=self.alternar_modo
        )
        
        # --- ENSAMBLAR VISTA ---
        contenido = [
            ft.Container(height=20),
            self.titulo,
            ft.Container(height=10),
            self.logo,
            ft.Container(height=15),
            self.eslogan_servicio,
            self.eslogan_frase,
            ft.Container(height=10),
            self.subtitulo,
            ft.Container(height=20),
            self.txt_id,
            self.txt_nombre,
            self.txt_clave,
            ft.Container(height=10),
            self.btn_accion,
            self.btn_alternar,
            ft.Container(height=20), # Un poco de espacio extra al final para que el teclado no pegue con el borde
        ]
        
        # Envolvemos todo en SafeArea para que el teclado no tape los campos
        self.controls = [
            ft.SafeArea(
                content=ft.Column(
                    contenido,
                    alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    scroll=ft.ScrollMode.AUTO # Permite hacer scroll si el teclado ocupa mucho espacio
                ),
                expand=True
            )
        ]
        self.alignment = ft.MainAxisAlignment.CENTER
        self.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    def alternar_modo(self, e):
        """Cambia entre la vista de Login y la de Registro."""
        self.modo_registro = not self.modo_registro
        
        if self.modo_registro:
            self.subtitulo.value = "Crea una cuenta nueva"
            self.txt_nombre.visible = True
            self.btn_accion.content = ft.Text("Registrarme", color="white")
            self.btn_alternar.content = ft.Text("¿Ya tienes cuenta? Inicia sesión", color="#2C5F4E")
        else:
            self.subtitulo.value = "Inicia sesión para continuar"
            self.txt_nombre.visible = False
            self.btn_accion.content = ft.Text("Iniciar Sesión", color="white")
            self.btn_alternar.content = ft.Text("¿No tienes cuenta? Regístrate aquí", color="#2C5F4E")
            
        self.update()

    def procesar_formulario(self, e):
        """Maneja tanto el Login como el Registro."""
        id_emp = self.txt_id.value.strip()
        clave = self.txt_clave.value.strip()
        
        if not id_emp or not clave:
            self.mostrar_mensaje("Por favor, llena todos los campos", es_error=True)
            return

        if self.modo_registro:
            nombre = self.txt_nombre.value.strip()
            if not nombre:
                self.mostrar_mensaje("El nombre es obligatorio", es_error=True)
                return
            
            exito, mensaje = AuthController.registrar_usuario(id_emp, nombre, clave)
            if exito:
                self.mostrar_mensaje("¡Registro exitoso! Ahora puedes iniciar sesión.", es_error=False)
                self.alternar_modo(None)
            else:
                self.mostrar_mensaje(mensaje, es_error=True)
        else:
            exito, mensaje = AuthController.iniciar_sesion(id_emp, clave)
            if exito:
                from views.dashboard_view import DashboardView
                self.page.controls.clear()
                self.page.add(DashboardView(self.page, id_emp, mensaje))
            else:
                self.mostrar_mensaje(mensaje, es_error=True)

    def mostrar_mensaje(self, texto, es_error=True):
        """Muestra un SnackBar con el mensaje."""
        color = ft.Colors.RED_400 if es_error else ft.Colors.GREEN_400
        self.page.show_dialog(
            ft.SnackBar(
                content=ft.Text(texto, color="white"),
                bgcolor=color
            )
        )