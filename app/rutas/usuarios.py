"""Rutas de administración de usuarios."""
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from sqlalchemy import text
from ..extensions import db
from ..decoradores import requiere_sesion

usuarios_bp = Blueprint("usuarios", __name__)


@usuarios_bp.route("/usuarios")
@requiere_sesion("administrador")
def administrar_usuarios():
    consulta = text("""
        SELECT
            u.id_usuario,
            u.nombre_completo,
            u.correo,
            u.telefono,
            u.estado_cuenta,
            r.nombre_rol
        FROM usuarios AS u
        JOIN roles AS r ON u.id_rol = r.id_rol
        ORDER BY u.fecha_creacion DESC
    """)

    usuarios = db.session.execute(
        consulta
    ).mappings().all()

    return render_template(
        "usuarios.html",
        usuarios=usuarios
    )


@usuarios_bp.route("/usuarios/<int:id_usuario>/estado", methods=["POST"])
@requiere_sesion("administrador")
def cambiar_estado_usuario(id_usuario):
    nuevo_estado = request.form.get("estado", "")

    if nuevo_estado not in ("activa", "bloqueada"):
        return "Estado no permitido.", 400

    if id_usuario == session.get("id_usuario"):
        flash(
            "No puedes cambiar el estado de tu propia cuenta.",
            "error"
        )
        return redirect(url_for("usuarios.administrar_usuarios"))

    consulta = text("""
        SELECT id_usuario, estado_cuenta
        FROM usuarios
        WHERE id_usuario = :id
    """)

    usuario = db.session.execute(
        consulta,
        {"id": id_usuario}
    ).mappings().first()

    if usuario is None:
        return "Usuario no encontrado.", 404

    db.session.execute(
        text("""
            UPDATE usuarios
            SET estado_cuenta = :estado
            WHERE id_usuario = :id
        """),
        {
            "estado": nuevo_estado,
            "id": id_usuario
        }
    )

    db.session.commit()

    flash("Estado de la cuenta actualizado.", "correcto")
    return redirect(url_for("usuarios.administrar_usuarios"))
