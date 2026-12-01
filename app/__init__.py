"""Aplicación EnvíoMX: fábrica de la app Flask."""
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask

from .config import cargar_configuracion
from .extensions import db

RAIZ_PROYECTO = Path(__file__).resolve().parent.parent


def create_app():
    """Crea y configura la aplicación (rutas, base de datos y correo)."""
    load_dotenv(RAIZ_PROYECTO / ".env")

    app = Flask(__name__)
    app.config.update(cargar_configuracion())

    faltantes = [
        nombre
        for nombre, clave in (
            ("SECRET_KEY", "SECRET_KEY"),
            ("DATABASE_URL", "SQLALCHEMY_DATABASE_URI"),
        )
        if not app.config.get(clave)
    ]
    if faltantes:
        raise RuntimeError(
            "Faltan variables en el archivo .env: "
            + ", ".join(faltantes)
            + ". Copia .env.example a .env y complétalo."
        )

    db.init_app(app)

    # Se importa aquí para evitar importaciones circulares.
    from .rutas import registrar_rutas

    registrar_rutas(app)

    return app
