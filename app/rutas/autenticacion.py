"""Rutas de autenticación: login, activación, recuperación y cambio de contraseña."""
import hashlib
import hmac
from flask import Blueprint, current_app, flash, redirect, render_template, request, session, url_for
from sqlalchemy import text
from werkzeug.security import check_password_hash, generate_password_hash
from itsdangerous import BadSignature, SignatureExpired
from ..extensions import db
from ..decoradores import requiere_sesion
from ..servicios.tokens import crear_token_cuenta, validar_token_cuenta
from ..servicios.correo import enviar_correo

autenticacion_bp = Blueprint("autenticacion", __name__)


@autenticacion_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        correo = request.form.get("correo", "").strip().lower()
        contrasena = request.form.get("contrasena", "")

        consulta = text("""
            SELECT
                u.id_usuario,
                u.nombre_completo,
                u.correo,
                u.password_hash,
                u.estado_cuenta,
                r.nombre_rol
            FROM usuarios AS u
            JOIN roles AS r ON u.id_rol = r.id_rol
            WHERE u.correo = :correo
            LIMIT 1
        """)

        usuario = db.session.execute(
            consulta,
            {"correo": correo}
        ).mappings().first()

        if (
            not usuario
            or not usuario["password_hash"]
            or not check_password_hash(
                usuario["password_hash"],
                contrasena
            )
        ):
            flash("Correo o contraseña incorrectos.", "error")

        elif usuario["estado_cuenta"] != "activa":
            flash("La cuenta no está activa.", "error")

        else:
            session.clear()
            session["id_usuario"] = usuario["id_usuario"]
            session["nombre_completo"] = usuario["nombre_completo"]
            session["rol"] = usuario["nombre_rol"]

            roles_internos = (
                "analista",
                "gerente",
                "administrador"
            )

            if usuario["nombre_rol"] in roles_internos:
                return redirect(
                    url_for("cotizaciones.historial_cotizaciones")
                )

            if usuario["nombre_rol"] == "vendedor_especialista":
                return redirect(url_for("asignaciones.mis_asignaciones"))

            if usuario["nombre_rol"] == "cliente":
                return redirect(url_for("cotizaciones.mis_cotizaciones"))

            return redirect(url_for("principal.inicio"))

    return render_template("login.html")


@autenticacion_bp.route("/activar-cuenta/<token>", methods=["GET", "POST"])
def activar_cuenta(token):
    try:
        datos = validar_token_cuenta(token, "activacion")
    except SignatureExpired:
        flash("El enlace de activación venció. Solicita uno nuevo al equipo de EnvíoMX.", "error")
        return redirect(url_for("autenticacion.login"))
    except BadSignature:
        flash("El enlace de activación no es válido.", "error")
        return redirect(url_for("autenticacion.login"))

    if datos.get("proposito") != "activacion":
        flash("El enlace de activación no es válido.", "error")
        return redirect(url_for("autenticacion.login"))

    usuario = db.session.execute(
        text("""
            SELECT id_usuario, nombre_completo, estado_cuenta, password_hash
            FROM usuarios
            WHERE id_usuario = :id_usuario
              AND id_rol = (
                  SELECT id_rol FROM roles WHERE nombre_rol = 'cliente'
              )
            LIMIT 1
        """),
        {"id_usuario": datos.get("id_usuario")}
    ).mappings().first()

    if (
        not usuario
        or usuario["estado_cuenta"] != "pendiente"
        or usuario["password_hash"]
    ):
        flash("La cuenta ya fue activada o el enlace dejó de ser válido.", "advertencia")
        return redirect(url_for("autenticacion.login"))

    if request.method == "POST":
        nueva = request.form.get("contrasena", "")
        confirmacion = request.form.get("confirmacion", "")

        if len(nueva) < 12:
            flash("La contraseña debe tener al menos 12 caracteres.", "error")
        elif nueva != confirmacion:
            flash("Las contraseñas no coinciden.", "error")
        else:
            db.session.execute(
                text("""
                    UPDATE usuarios
                    SET password_hash = :password_hash,
                        estado_cuenta = 'activa'
                    WHERE id_usuario = :id_usuario
                      AND estado_cuenta = 'pendiente'
                      AND password_hash IS NULL
                """),
                {
                    "password_hash": generate_password_hash(nueva),
                    "id_usuario": usuario["id_usuario"]
                }
            )
            db.session.commit()
            flash("Tu cuenta fue activada. Ya puedes iniciar sesión.", "correcto")
            return redirect(url_for("autenticacion.login"))

    return render_template("activar_cuenta.html", nombre=usuario["nombre_completo"])


@autenticacion_bp.route("/recuperar-contrasena", methods=["GET", "POST"])
def recuperar_contrasena():
    if request.method == "POST":
        correo = request.form.get("correo", "").strip().lower()
        usuario = db.session.execute(
            text("""
                SELECT id_usuario, nombre_completo, correo, password_hash
                FROM usuarios
                WHERE correo = :correo
                  AND estado_cuenta = 'activa'
                LIMIT 1
            """),
            {"correo": correo}
        ).mappings().first()

        # Se muestra el mismo mensaje exista o no la cuenta, para no revelar
        # qué direcciones están registradas en EnvíoMX.
        if usuario and usuario["password_hash"]:
            token = crear_token_cuenta(
                usuario["id_usuario"],
                "recuperacion",
                usuario["password_hash"]
            )
            enlace = url_for(
                "autenticacion.restablecer_contrasena",
                token=token,
                _external=True
            )
            cuerpo = (
                f"Hola {usuario['nombre_completo']},\n\n"
                "Recibimos una solicitud para cambiar la contraseña de tu cuenta EnvíoMX.\n\n"
                "Para establecer una contraseña nueva, abre este enlace:\n"
                f"{enlace}\n\n"
                "El enlace vence en una hora y queda invalidado cuando cambies tu contraseña.\n"
                "Si no solicitaste este cambio, ignora este correo.\n\n"
                "Equipo EnvíoMX."
            )
            if not enviar_correo(
                usuario["correo"],
                "Recuperación de contraseña - EnvíoMX",
                cuerpo
            ):
                current_app.logger.warning(
                    "No se pudo enviar correo de recuperación a %s.", correo
                )

        flash(
            "Si el correo corresponde a una cuenta activa, recibirás instrucciones para recuperar tu contraseña.",
            "correcto"
        )
        return redirect(url_for("autenticacion.recuperar_contrasena"))

    return render_template("recuperar_contrasena.html")


@autenticacion_bp.route("/restablecer-contrasena/<token>", methods=["GET", "POST"])
def restablecer_contrasena(token):
    try:
        datos = validar_token_cuenta(token, "recuperacion")
    except SignatureExpired:
        flash("El enlace de recuperación venció. Solicita uno nuevo.", "error")
        return redirect(url_for("autenticacion.recuperar_contrasena"))
    except BadSignature:
        flash("El enlace de recuperación no es válido.", "error")
        return redirect(url_for("autenticacion.recuperar_contrasena"))

    if datos.get("proposito") != "recuperacion":
        flash("El enlace de recuperación no es válido.", "error")
        return redirect(url_for("autenticacion.recuperar_contrasena"))

    usuario = db.session.execute(
        text("""
            SELECT id_usuario, password_hash, estado_cuenta
            FROM usuarios
            WHERE id_usuario = :id_usuario
            LIMIT 1
        """),
        {"id_usuario": datos.get("id_usuario")}
    ).mappings().first()

    if not usuario or usuario["estado_cuenta"] != "activa" or not usuario["password_hash"]:
        flash("La cuenta o el enlace de recuperación ya no son válidos.", "error")
        return redirect(url_for("autenticacion.recuperar_contrasena"))

    clave = current_app.config["SECRET_KEY"].encode("utf-8")
    huella_actual = hmac.new(
        clave, usuario["password_hash"].encode("utf-8"), hashlib.sha256
    ).hexdigest()
    if not hmac.compare_digest(datos.get("huella", ""), huella_actual):
        flash("Este enlace ya fue utilizado o la contraseña cambió. Solicita uno nuevo.", "error")
        return redirect(url_for("autenticacion.recuperar_contrasena"))

    if request.method == "POST":
        nueva = request.form.get("contrasena", "")
        confirmacion = request.form.get("confirmacion", "")

        if len(nueva) < 12:
            flash("La contraseña debe tener al menos 12 caracteres.", "error")
        elif nueva != confirmacion:
            flash("Las contraseñas no coinciden.", "error")
        elif check_password_hash(usuario["password_hash"], nueva):
            flash("La nueva contraseña debe ser diferente de la anterior.", "error")
        else:
            db.session.execute(
                text("""
                    UPDATE usuarios
                    SET password_hash = :password_hash
                    WHERE id_usuario = :id_usuario
                """),
                {
                    "password_hash": generate_password_hash(nueva),
                    "id_usuario": usuario["id_usuario"]
                }
            )
            db.session.commit()
            flash("Tu contraseña fue actualizada. Ya puedes iniciar sesión.", "correcto")
            return redirect(url_for("autenticacion.login"))

    return render_template("restablecer_contrasena.html")


@autenticacion_bp.route("/logout")
def logout():
    session.clear()
    flash("Has cerrado sesión.", "correcto")
    return redirect(url_for("autenticacion.login"))


@autenticacion_bp.route("/cambiar-contrasena", methods=["GET", "POST"])
@requiere_sesion()
def cambiar_contrasena():
    if request.method == "POST":
        actual = request.form.get("contrasena_actual", "")
        nueva = request.form.get("contrasena_nueva", "")
        confirmacion = request.form.get("confirmacion", "")

        consulta = text("""
            SELECT password_hash
            FROM usuarios
            WHERE id_usuario = :id
        """)

        usuario = db.session.execute(
            consulta,
            {"id": session["id_usuario"]}
        ).mappings().first()

        if not usuario or not usuario["password_hash"]:
            flash("No se pudo verificar la cuenta.", "error")

        elif not check_password_hash(
            usuario["password_hash"], actual
        ):
            flash("La contraseña actual es incorrecta.", "error")

        elif len(nueva) < 12:
            flash(
                "La nueva contraseña debe tener al menos 12 caracteres.",
                "error"
            )

        elif nueva != confirmacion:
            flash("Las contraseñas nuevas no coinciden.", "error")

        elif nueva == actual:
            flash(
                "La nueva contraseña debe ser diferente.",
                "error"
            )

        else:
            nuevo_hash = generate_password_hash(nueva)

            db.session.execute(
                text("""
                    UPDATE usuarios
                    SET password_hash = :password_hash
                    WHERE id_usuario = :id
                """),
                {
                    "password_hash": nuevo_hash,
                    "id": session["id_usuario"]
                }
            )

            db.session.commit()
            flash("Contraseña actualizada correctamente.", "correcto")
            return redirect(url_for("autenticacion.cambiar_contrasena"))

    return render_template("cambiar_contrasena.html")
