from datetime import datetime

class ReporteMantenimiento:
    def __init__(self, id_reporte, id_empleado, equipo, notas_diagnostico):
        self.id_reporte = id_reporte
        self.id_empleado = id_empleado
        self.equipo = equipo  # Objeto de la clase Equipo
        self.notas_diagnostico = notas_diagnostico
        
        # Campos que se llenan después
        self.latitud = 0.0
        self.longitud = 0.0
        self.foto_antes_path = ""
        self.foto_despues_path = ""
        self.firma_hash = ""
        self.fecha_hora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")