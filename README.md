# EnvíoMX

Aplicación web en Flask para cotizar y administrar envíos: clientes, vendedores
especialistas y administradores, con base de datos MySQL y correos por SMTP.

## Estructura del proyecto

```
EnviosMX/
├── app/                      Paquete de la aplicación
│   ├── __init__.py           Fábrica create_app()
│   ├── config.py             Configuración desde .env
│   ├── extensions.py         Objeto db (SQLAlchemy)
│   ├── decoradores.py        requiere_sesion (control de acceso por rol)
│   ├── servicios/
│   │   ├── correo.py         enviar_correo (SMTP)
│   │   └── tokens.py         Tokens de activación y recuperación
│   ├── rutas/                Un blueprint por tema
│   │   ├── principal.py          /  y  /prueba-db
│   │   ├── autenticacion.py      login, activar/recuperar/cambiar contraseña
│   │   ├── cotizaciones.py       cotizar, historial, decisiones, envío
│   │   ├── asignaciones.py       asignación de vendedores
│   │   ├── usuarios.py           administración de usuarios
│   │   └── administracion.py     panel, exportar Excel, desempeño
│   ├── templates/            Plantillas HTML (Jinja2)
│   └── static/css/           Estilos
├── database/
│   ├── esquema_y_datos.sql   Respaldo completo más reciente (2026-12-01)
│   ├── por_tabla/            El mismo respaldo, un archivo por tabla
│   └── respaldos/            Respaldos anteriores
├── scripts/                  Utilidades (se ejecutan desde la raíz)
├── run.py                    Punto de entrada
├── requirements.txt
└── .env.example              Plantilla de variables de entorno
```

## Puesta en marcha

1. Crear y activar un entorno virtual, e instalar dependencias:

   ```
   python -m venv .venv
   .venv\Scripts\activate        # Windows  (Linux/macOS: source .venv/bin/activate)
   pip install -r requirements.txt
   ```

2. Crear la base de datos importando el respaldo:

   ```
   mysql -u root -p < database/esquema_y_datos.sql
   ```

3. Copiar `.env.example` a `.env` y completar `SECRET_KEY`, `DATABASE_URL` y
   los datos de correo.

4. Ejecutar:

   ```
   python run.py
   ```

   También funciona `flask --app app run --debug`.

## Scripts

Se ejecutan desde la raíz del proyecto:

| Comando | Para qué sirve |
|---|---|
| `python scripts/crear_administrador.py` | Crea una cuenta de administrador |
| `python scripts/crear_usuarios_prueba.py` | Crea un cliente y un vendedor de prueba |
| `python scripts/probar_correo.py` | Prueba la conexión SMTP sin Flask |
| `python scripts/probar_correo_flask.py` | Prueba el envío de correo desde la app |

## Nota sobre los endpoints

Las rutas están organizadas en blueprints, por lo que los nombres de endpoint
llevan prefijo: `url_for('autenticacion.login')`, `url_for('cotizaciones.cotizar')`,
`url_for('principal.inicio')`, etc.
