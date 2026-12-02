import flet as ft
from core.database import inicializar_db
from views.login_view import LoginView

def main(page: ft.Page):
    # 1. Configuración de la ventana (para que se vea como celular en PC)
    page.title = "App Registro Técnico"
    page.window.width = 400
    page.window.height = 800
    page.bgcolor = ft.Colors.WHITE
    page.padding = 20
    
    # 2. Iniciar Base de Datos
    inicializar_db()
    
    # 3. Cargar la vista de Login
    page.add(LoginView(page))

# Ejecutar la app con la sintaxis de Flet 1.1.2
ft.run(main)