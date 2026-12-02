from core.database import get_connection
from services.crypto_service import generar_hash_sha256

class AuthController:
    @staticmethod
    def registrar_usuario(id_empleado, nombre, clave_plana):
        """Registra un nuevo técnico con su clave hasheada."""
        conn = get_connection()
        cursor = conn.cursor()
        
        # Verificar si el usuario ya existe
        cursor.execute("SELECT * FROM tecnicos WHERE id_empleado = ?", (id_empleado,))
        if cursor.fetchone():
            conn.close()
            return False, "El ID de empleado ya está registrado."
        
        # Hashear la contraseña antes de guardarla
        clave_hash = generar_hash_sha256(clave_plana)
        
        try:
            cursor.execute(
                "INSERT INTO tecnicos (id_empleado, nombre, clave_hash) VALUES (?, ?, ?)",
                (id_empleado, nombre, clave_hash)
            )
            conn.commit()
            return True, "Usuario registrado exitosamente."
        except Exception as e:
            return False, f"Error al registrar: {e}"
        finally:
            conn.close()

    @staticmethod
    def iniciar_sesion(id_empleado, clave_plana):
        """Valida las credenciales comparando el hash."""
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM tecnicos WHERE id_empleado = ?", (id_empleado,))
        usuario = cursor.fetchone()
        conn.close()
        
        if usuario:
            # Hashear la clave ingresada y comparar con la guardada
            clave_ingresada_hash = generar_hash_sha256(clave_plana)
            if usuario["clave_hash"] == clave_ingresada_hash:
                return True, usuario["nombre"]
        
        return False, "ID o contraseña incorrectos."