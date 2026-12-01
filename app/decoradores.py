"""Decoradores de control de acceso."""
from functools import wraps
from flask import flash, redirect, session, url_for


def requiere_sesion(*roles_permitidos):
    def decorador(funcion):
        @wraps(funcion)
        def envoltura(*args, **kwargs):
            if not session.get("id_usuario"):
                flash("Inicia sesión para continuar.", "advertencia")
                return redirect(url_for("autenticacion.login"))

            if (
                roles_permitidos
                and session.get("rol") not in roles_permitidos
            ):
                return "No tienes permisos para acceder a esta sección.", 403

            return funcion(*args, **kwargs)

        return envoltura

    return decorador
