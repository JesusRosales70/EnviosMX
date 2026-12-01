"""Rutas públicas: inicio y prueba de conexión a la base de datos."""
from flask import Blueprint, current_app, render_template
from sqlalchemy import text
from ..extensions import db

principal_bp = Blueprint("principal", __name__)


@principal_bp.route("/")
def inicio():
    consulta = text("""
        SELECT id_servicio, nombre, descripcion,
               tiempo_estimado_dias, precio_base
        FROM servicios
        WHERE activo = TRUE
        ORDER BY id_servicio
    """)

    servicios = db.session.execute(
        consulta
    ).mappings().all()

    return render_template(
        "index.html",
        servicios=servicios
    )


@principal_bp.route("/prueba-db")
def prueba_db():
    try:
        resultado = db.session.execute(
            text("SELECT DATABASE()")
        ).scalar_one()

        return (
            "Conexion exitosa con MySQL. "
            f"Base de datos activa: {resultado}"
        )

    except Exception:
        db.session.rollback()
        current_app.logger.exception("Error al conectar con MySQL")

        return (
            "No se pudo conectar con MySQL. "
            "Revisa la terminal de Flask."
        ), 500
