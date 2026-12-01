import sys
from pathlib import Path

# Permite ejecutar el script desde cualquier carpeta.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import create_app
from app.extensions import db
from sqlalchemy import text
from werkzeug.security import generate_password_hash

app = create_app()


usuarios_prueba = [
    {
        "nombre": "Cliente de Prueba Jason",
        "correo": "jasonprueba1enviomx@gmail.com",
        "telefono": "6751011010",
        "password": "EnvioMX0101",
        "rol": "cliente"
    },
    {
        "nombre": "Vendedor de Prueba Jason",
        "correo": "jasonpruebavendedor1enviomx@gmail.com",
        "telefono": "6181010101",
        "password": "EnvioMX0101",
        "rol": "vendedor_especialista"
    }
]


with app.app_context():

    for usuario in usuarios_prueba:

        # Buscar el rol correspondiente.
        consulta_rol = db.session.execute(
            text("""
                SELECT id_rol
                FROM roles
                WHERE nombre_rol = :rol
            """),
            {"rol": usuario["rol"]}
        ).first()

        if consulta_rol is None:
            print(
                f"No existe el rol: {usuario['rol']}"
            )
            continue

        # Comprobar si el correo ya está registrado.
        usuario_existente = db.session.execute(
            text("""
                SELECT id_usuario
                FROM usuarios
                WHERE correo = :correo
            """),
            {"correo": usuario["correo"]}
        ).first()

        if usuario_existente:
            print(
                f"El usuario ya existe: {usuario['correo']}"
            )
            continue

        # Generar hash seguro de la contraseña.
        password_hash = generate_password_hash(
            usuario["password"]
        )

        # Insertar el usuario.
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
                "id_rol": consulta_rol.id_rol,
                "nombre": usuario["nombre"],
                "correo": usuario["correo"],
                "telefono": usuario["telefono"],
                "password_hash": password_hash
            }
        )

        db.session.commit()

        print(
            f"Usuario creado correctamente: {usuario['correo']}"
        )

    print("\nProceso terminado.")