import uuid
from datetime import datetime
from core.database import get_connection
from models.reporte import ReporteMantenimiento

class ReportController:
    @staticmethod
    def contar_reportes_hoy(id_empleado):
        """Cuenta cuántos reportes se han hecho hoy por este técnico."""
        conn = get_connection()
        cursor = conn.cursor()
        fecha_hoy = datetime.now().strftime("%Y-%m-%d")
        
        cursor.execute(
            "SELECT COUNT(*) FROM reportes WHERE id_empleado = ? AND fecha_hora LIKE ?",
            (id_empleado, f"{fecha_hoy}%")
        )
        cantidad = cursor.fetchone()[0]
        conn.close()
        return cantidad

    @staticmethod
    def guardar_reporte(reporte: ReporteMantenimiento):
        """Guarda el reporte en la base de datos."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO reportes (
                id_reporte, id_empleado, tipo_equipo, marca_modelo, numero_serie,
                notas_diagnostico, latitud, longitud, foto_antes_path, foto_despues_path,
                firma_hash, fecha_hora
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            reporte.id_reporte, reporte.id_empleado, reporte.equipo.tipo_equipo,
            reporte.equipo.marca_modelo, reporte.equipo.numero_serie,
            reporte.notas_diagnostico, reporte.latitud, reporte.longitud,
            reporte.foto_antes_path, reporte.foto_despues_path,
            reporte.firma_hash, reporte.fecha_hora
        ))
        conn.commit()
        conn.close()
        return True

    @staticmethod
    def obtener_historial(id_empleado, filtro=""):
        """Obtiene todos los reportes de un técnico, con filtro opcional."""
        conn = get_connection()
        cursor = conn.cursor()
        
        query = "SELECT * FROM reportes WHERE id_empleado = ?"
        params = [id_empleado]
        
        if filtro:
            query += " AND (numero_serie LIKE ? OR marca_modelo LIKE ? OR id_reporte LIKE ?)"
            params.extend([f"%{filtro}%", f"%{filtro}%", f"%{filtro}%"])
            
        query += " ORDER BY fecha_hora DESC"
        
        cursor.execute(query, params)
        reportes = cursor.fetchall()
        conn.close()
        return reportes

    @staticmethod
    def obtener_reporte_por_id(id_reporte):
        """Obtiene un solo reporte por su ID."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM reportes WHERE id_reporte = ?", (id_reporte,))
        reporte = cursor.fetchone()
        conn.close()
        return reporte