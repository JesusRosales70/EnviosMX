"""Configuración de la aplicación, leída desde variables de entorno (.env)."""
import os

VERDADEROS = ("true", "1", "yes", "si", "sí")


def cargar_configuracion():
    """Devuelve el diccionario de configuración de Flask.

    Se llama después de load_dotenv(), de modo que las variables del
    archivo .env ya estén disponibles en os.environ.
    """
    usuario_correo = os.getenv("MAIL_USERNAME")

    return {
        "SECRET_KEY": os.getenv("SECRET_KEY"),
        "SQLALCHEMY_DATABASE_URI": os.getenv("DATABASE_URL"),
        "SQLALCHEMY_TRACK_MODIFICATIONS": False,
        # Configuración SMTP: los datos sensibles se obtienen desde .env.
        "MAIL_SERVER": os.getenv("MAIL_SERVER", "smtp.gmail.com"),
        "MAIL_PORT": int(os.getenv("MAIL_PORT", "587")),
        "MAIL_USE_TLS": os.getenv("MAIL_USE_TLS", "True").strip().lower()
        in VERDADEROS,
        "MAIL_USERNAME": usuario_correo,
        "MAIL_PASSWORD": os.getenv("MAIL_PASSWORD"),
        "MAIL_DEFAULT_SENDER": os.getenv("MAIL_DEFAULT_SENDER", usuario_correo),
    }
