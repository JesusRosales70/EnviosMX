"""Tokens firmados para activar o recuperar cuentas."""
import hashlib
import hmac
from flask import current_app
from itsdangerous import URLSafeTimedSerializer


def crear_token_cuenta(id_usuario, proposito, password_hash=None):
    """Crea un enlace firmado para activar o recuperar una cuenta."""
    serializer = URLSafeTimedSerializer(current_app.config["SECRET_KEY"])
    datos = {"id_usuario": id_usuario, "proposito": proposito}

    # El identificador invalida los enlaces de recuperación anteriores
    # cuando la contraseña cambia, sin exponer el hash en el enlace.
    if proposito == "recuperacion" and password_hash:
        clave = current_app.config["SECRET_KEY"].encode("utf-8")
        huella = hmac.new(
            clave, password_hash.encode("utf-8"), hashlib.sha256
        ).hexdigest()
        datos["huella"] = huella

    return serializer.dumps(datos, salt=f"enviomx-{proposito}")


def validar_token_cuenta(token, proposito):
    """Valida firma y vigencia de un token (una hora)."""
    serializer = URLSafeTimedSerializer(current_app.config["SECRET_KEY"])
    return serializer.loads(
        token,
        salt=f"enviomx-{proposito}",
        max_age=3600
    )
