class Equipo:
    def __init__(self, tipo_equipo, marca_modelo, numero_serie):
        # tipo_equipo puede ser 'Laptop' o 'Celular'
        self.tipo_equipo = tipo_equipo
        self.marca_modelo = marca_modelo
        self.numero_serie = numero_serie

    def obtener_detalles(self):
        return f"{self.tipo_equipo}: {self.marca_modelo} (Serie: {self.numero_serie})"