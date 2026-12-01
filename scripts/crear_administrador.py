import sys
from getpass import getpass
from pathlib import Path

# Permite ejecutar el script desde cualquier carpeta.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import text
from werkzeug.security import generate_password_hash

from app import create_app
from app.extensions import db

app = create_app()


nombre = input("Nombre del administrador: ").strip()
correo = input("Correo de prueba: ").strip().lower()
telefono = input("Teléfono de prueba: ").strip()
contrasena = getpass("Crea una contraseña de al menos 12 caracteres: ")
confirmacion = getpass("Confirma la contraseña: ")

if not nombre or "@" not in correo:
    raise SystemExit("El nombre o el correo no son válidos.")

if len(contrasena) < 12:
    raise SystemExit("La contraseña debe tener al menos 12 caracteres.")

if contrasena != confirmacion:
    raise SystemExit("Las contraseñas no coinciden.")

with app.app_context():
    existente = db.session.execute(
        text("""
            SELECT id_usuario
            FROM usuarios
            WHERE correo = :correo
        """),
        {"correo": correo}
    ).scalar()

    if existente is not None:
        raise SystemExit(
            "Ese correo ya existe. Elige otro para la cuenta de prueba."
        )

    id_rol = db.session.execute(
        text("""
            SELECT id_rol
            FROM roles
            WHERE nombre_rol = 'administrador'
        """)
    ).scalar()

    if id_rol is None:
        raise SystemExit(
            "No se encontró el rol administrador en la tabla roles."
        )

    db.session.execute(
        text("""
            INSERT INTO usuarios (
                id_rol,
                nombre_completo,
                correo,
                telefono,
                password_hash,
                estado_cuenta
            )
            VALUES (
                :id_rol,
                :nombre,
                :correo,
                :telefono,
                :password_hash,
                'activa'
            )
        """),
        {
            "id_rol": id_rol,
            "nombre": nombre,
            "correo": correo,
            "telefono": telefono or None,
            "password_hash": generate_password_hash(contrasena)
        }
    )

    db.session.commit()

print("Cuenta de administrador creada correctamente.")