
import os
import smtplib
from pathlib import Path

from dotenv import load_dotenv
from email.message import EmailMessage

# Cargar variables del archivo .env de la raíz del proyecto
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

# Obtener configuración SMTP
servidor = os.getenv("MAIL_SERVER")
puerto = int(os.getenv("MAIL_PORT", "587"))
usuario = os.getenv("MAIL_USERNAME")
contrasena = os.getenv("MAIL_PASSWORD")
remitente = os.getenv("MAIL_DEFAULT_SENDER")

# Crear mensaje de prueba
mensaje = EmailMessage()

mensaje["Subject"] = "Prueba de correo - EnvíoMX"
mensaje["From"] = remitente
mensaje["To"] = usuario

mensaje.set_content("""
Hola.

Este es un correo de prueba enviado desde EnvíoMX.

La conexión SMTP con Gmail funciona correctamente.

Saludos,
Sistema EnvíoMX.
""")

try:
    print("Conectando con Gmail...")

    with smtplib.SMTP(servidor, puerto) as smtp:

        smtp.ehlo()
        smtp.starttls()
        smtp.ehlo()

        smtp.login(usuario, contrasena)

        smtp.send_message(mensaje)

    print("Correo enviado correctamente.")
    print("Revisa la bandeja de entrada de:", usuario)

except Exception as error:
    print("No fue posible enviar el correo.")
    print("Detalle del error:", error)
