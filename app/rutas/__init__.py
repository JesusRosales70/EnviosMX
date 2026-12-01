"""Registro de todos los blueprints de la aplicación."""
from .administracion import administracion_bp
from .asignaciones import asignaciones_bp
from .autenticacion import autenticacion_bp
from .cotizaciones import cotizaciones_bp
from .principal import principal_bp
from .usuarios import usuarios_bp

BLUEPRINTS = (
    principal_bp,
    autenticacion_bp,
    cotizaciones_bp,
    asignaciones_bp,
    usuarios_bp,
    administracion_bp,
)


def registrar_rutas(app):
    for blueprint in BLUEPRINTS:
        app.register_blueprint(blueprint)
