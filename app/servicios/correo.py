"""Envío de correos por SMTP."""
import smtplib
from email.message import EmailMessage
from flask import current_app


def enviar_correo(destinatario, asunto, cuerpo):
    """
    Envía un correo de texto mediante Gmail SMTP.
    Devuelve True si el envío fue correcto y False si ocurrió un error.
    """
    servidor = current_app.config.get("MAIL_SERVER")
    puerto = current_app.config.get("MAIL_PORT")
    usuario = current_app.config.get("MAIL_USERNAME")
    contrasena = current_app.config.get("MAIL_PASSWORD")
    remitente = current_app.config.get("MAIL_DEFAULT_SENDER")

    if not all((servidor, puerto, usuario, contrasena, remitente)):
        current_app.logger.error(
            "Configuración SMTP incompleta. Revisa las variables MAIL_ del .env."
        )
        return False

    if not destinatario or not asunto or cuerpo is None:
        current_app.logger.error("No se puede enviar el correo: faltan datos del mensaje.")
        return False

    mensaje = EmailMessage()
    mensaje["Subject"] = asunto
    mensaje["From"] = remitente
    mensaje["To"] = destinatario
    mensaje.set_content(cuerpo)

    try:
        with smtplib.SMTP(servidor, puerto, timeout=20) as smtp:
            smtp.ehlo()

            if current_app.config.get("MAIL_USE_TLS"):
                smtp.starttls()
                smtp.ehlo()

            smtp.login(usuario, contrasena)
            smtp.send_message(mensaje)

        current_app.logger.info("Correo enviado correctamente a %s.", destinatario)
        return True

    except Exception:
        current_app.logger.exception(
            "No fue posible enviar el correo a %s.", destinatario
        )
        return False
