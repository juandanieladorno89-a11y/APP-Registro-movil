import hashlib

def generar_hash_sha256(texto_o_bytes):
    """
    Genera un hash SHA-256.
    Acepta un string o una lista de bytes.
    """
    if isinstance(texto_o_bytes, str):
        texto_o_bytes = texto_o_bytes.encode('utf-8')
        
    hash_obj = hashlib.sha256(texto_o_bytes)
    return hash_obj.hexdigest()