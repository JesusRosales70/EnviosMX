"""Rutas de cotizaciones (cliente, vendedor y consulta de historial)."""
from uuid import uuid4
from flask import Blueprint, current_app, flash, redirect, render_template, request, session, url_for
from sqlalchemy import text
from ..extensions import db
from ..decoradores import requiere_sesion
from ..servicios.tokens import crear_token_cuenta
from ..servicios.correo import enviar_correo

cotizaciones_bp = Blueprint("cotizaciones", __name__)


@cotizaciones_bp.route("/cotizar", methods=["GET", "POST"])
def cotizar():
    consulta_servicios = text("""
        SELECT id_servicio, nombre, descripcion,
               tiempo_estimado_dias, precio_base
        FROM servicios
        WHERE activo = TRUE
        ORDER BY id_servicio
    """)

    servicios = db.session.execute(
        consulta_servicios
    ).mappings().all()

    error = None
    resultado = None

    servicio_seleccionado = request.args.get(
        "servicio", type=int
    )

    if request.method == "POST":
        servicio_seleccionado = request.form.get(
            "id_servicio", type=int
        )

        nombre = request.form.get(
            "nombre_completo", ""
        ).strip()

        correo = request.form.get(
            "correo", ""
        ).strip().lower()

        telefono = request.form.get(
            "telefono", ""
        ).strip()

        origen_direccion = request.form.get(
            "origen_direccion", ""
        ).strip()

        origen_ciudad = request.form.get(
            "origen_ciudad", ""
        ).strip()

        origen_estado = request.form.get(
            "origen_estado", ""
        ).strip()

        origen_cp = request.form.get(
            "origen_cp", ""
        ).strip()

        destino_direccion = request.form.get(
            "destino_direccion", ""
        ).strip()

        destino_ciudad = request.form.get(
            "destino_ciudad", ""
        ).strip()

        destino_estado = request.form.get(
            "destino_estado", ""
        ).strip()

        destino_cp = request.form.get(
            "destino_cp", ""
        ).strip()

        peso_kg = request.form.get(
            "peso_kg", type=float
        )

        largo_cm = request.form.get(
            "largo_cm", type=float
        )

        ancho_cm = request.form.get(
            "ancho_cm", type=float
        )

        alto_cm = request.form.get(
            "alto_cm", type=float
        )

        datos_obligatorios = [
            nombre, correo, telefono,
            origen_direccion, origen_ciudad,
            origen_estado, origen_cp,
            destino_direccion, destino_ciudad,
            destino_estado, destino_cp
        ]

        dimensiones = [largo_cm, ancho_cm, alto_cm]

        if not all(datos_obligatorios):
            error = "Completa todos los campos obligatorios."

        elif "@" not in correo or "." not in correo.split("@")[-1]:
            error = "Escribe un correo electrónico válido."

        elif peso_kg is None or peso_kg <= 0:
            error = "El peso debe ser mayor que cero."

        elif any(
            valor is not None and valor <= 0
            for valor in dimensiones
        ):
            error = "Las dimensiones deben ser mayores que cero."

        else:
            servicio = db.session.execute(
                text("""
                    SELECT id_servicio, nombre, precio_base
                    FROM servicios
                    WHERE id_servicio = :id_servicio
                      AND activo = TRUE
                """),
                {"id_servicio": servicio_seleccionado}
            ).mappings().first()

            if not servicio:
                error = "Selecciona un servicio disponible."

            else:
                rol_cliente = db.session.execute(
                    text("""
                        SELECT id_rol
                        FROM roles
                        WHERE nombre_rol = 'cliente'
                    """)
                ).mappings().first()

                if not rol_cliente:
                    error = (
                        "No se encontró el rol cliente. "
                        "Verifica los datos iniciales de MySQL."
                    )

                else:
                    try:
                        usuario = db.session.execute(
                            text("""
                                SELECT
                                    id_usuario,
                                    id_rol,
                                    password_hash,
                                    estado_cuenta
                                FROM usuarios
                                WHERE correo = :correo
                            """),
                            {"correo": correo}
                        ).mappings().first()

                        if (
                            usuario
                            and usuario["id_rol"] != rol_cliente["id_rol"]
                        ):
                            error = (
                                "Ese correo ya pertenece a una cuenta "
                                "del personal. Utiliza otro correo."
                            )

                        else:
                            if usuario:
                                id_usuario = usuario["id_usuario"]
                                necesita_activacion = (
                                    usuario["estado_cuenta"] == "pendiente"
                                    and not usuario["password_hash"]
                                )
                                nombre_cliente_correo = nombre

                            else:
                                necesita_activacion = True
                                nombre_cliente_correo = nombre
                                nuevo_usuario = db.session.execute(
                                    text("""
                                        INSERT INTO usuarios (
                                            id_rol,
                                            nombre_completo,
                                            correo,
                                            telefono,
                                            estado_cuenta
                                        )
                                        VALUES (
                                            :id_rol,
                                            :nombre,
                                            :correo,
                                            :telefono,
                                            'pendiente'
                                        )
                                    """),
                                    {
                                        "id_rol": rol_cliente["id_rol"],
                                        "nombre": nombre,
                                        "correo": correo,
                                        "telefono": telefono
                                    }
                                )

                                id_usuario = nuevo_usuario.lastrowid

                            cliente = db.session.execute(
                                text("""
                                    SELECT id_cliente
                                    FROM clientes
                                    WHERE id_usuario = :id_usuario
                                """),
                                {"id_usuario": id_usuario}
                            ).mappings().first()

                            if cliente:
                                id_cliente = cliente["id_cliente"]

                            else:
                                nuevo_cliente = db.session.execute(
                                    text("""
                                        INSERT INTO clientes (
                                            id_usuario,
                                            direccion,
                                            ciudad,
                                            estado,
                                            codigo_postal
                                        )
                                        VALUES (
                                            :id_usuario,
                                            :direccion,
                                            :ciudad,
                                            :estado,
                                            :codigo_postal
                                        )
                                    """),
                                    {
                                        "id_usuario": id_usuario,
                                        "direccion": origen_direccion,
                                        "ciudad": origen_ciudad,
                                        "estado": origen_estado,
                                        "codigo_postal": origen_cp
                                    }
                                )

                                id_cliente = nuevo_cliente.lastrowid

                            folio = (
                                "COT-" + uuid4().hex[:10].upper()
                            )

                            db.session.execute(
                                text("""
                                    INSERT INTO cotizaciones (
                                        folio,
                                        id_cliente,
                                        id_servicio,
                                        origen_direccion,
                                        origen_ciudad,
                                        origen_estado,
                                        origen_cp,
                                        destino_direccion,
                                        destino_ciudad,
                                        destino_estado,
                                        destino_cp,
                                        peso_kg,
                                        largo_cm,
                                        ancho_cm,
                                        alto_cm,
                                        importe_estimado
                                    )
                                    VALUES (
                                        :folio,
                                        :id_cliente,
                                        :id_servicio,
                                        :origen_direccion,
                                        :origen_ciudad,
                                        :origen_estado,
                                        :origen_cp,
                                        :destino_direccion,
                                        :destino_ciudad,
                                        :destino_estado,
                                        :destino_cp,
                                        :peso_kg,
                                        :largo_cm,
                                        :ancho_cm,
                                        :alto_cm,
                                        :importe_estimado
                                    )
                                """),
                                {
                                    "folio": folio,
                                    "id_cliente": id_cliente,
                                    "id_servicio": servicio["id_servicio"],
                                    "origen_direccion": origen_direccion,
                                    "origen_ciudad": origen_ciudad,
                                    "origen_estado": origen_estado,
                                    "origen_cp": origen_cp,
                                    "destino_direccion": destino_direccion,
                                    "destino_ciudad": destino_ciudad,
                                    "destino_estado": destino_estado,
                                    "destino_cp": destino_cp,
                                    "peso_kg": peso_kg,
                                    "largo_cm": largo_cm,
                                    "ancho_cm": ancho_cm,
                                    "alto_cm": alto_cm,
                                    "importe_estimado": servicio["precio_base"]
                                }
                            )

                            db.session.commit()

                            # Notificar al cliente que su solicitud fue registrada.
                            cuerpo_correo = (
                                f"Hola {nombre},\n\n"
                                "Tu solicitud de cotización fue registrada correctamente "
                                "en EnvíoMX.\n\n"
                                f"Folio: {folio}\n"
                                f"Servicio solicitado: {servicio['nombre']}\n"
                                f"Importe estimado inicial: ${servicio['precio_base']}\n\n"
                                "Nuestro equipo revisará tu solicitud. Cuando un vendedor "
                                "prepare y envíe la cotización, recibirás otro correo "
                                "para avisarte que ya puedes consultarla en tu cuenta.\n\n"
                                "Gracias por utilizar EnvíoMX."
                            )

                            if not enviar_correo(
                                correo,
                                f"Solicitud de cotización recibida - {folio}",
                                cuerpo_correo
                            ):
                                current_app.logger.warning(
                                    "La cotización %s se guardó, pero no se pudo enviar "
                                    "el correo de confirmación.",
                                    folio
                                )

                            # Las cuentas nuevas o pendientes sin contraseña reciben
                            # un enlace para activar su acceso y definir su contraseña.
                            if necesita_activacion:
                                token_activacion = crear_token_cuenta(
                                    id_usuario, "activacion"
                                )
                                enlace_activacion = url_for(
                                    "autenticacion.activar_cuenta",
                                    token=token_activacion,
                                    _external=True
                                )
                                cuerpo_activacion = (
                                    f"Hola {nombre_cliente_correo},\n\n"
                                    "Tu cuenta de cliente en EnvíoMX está lista para activarse.\n\n"
                                    "Para activar tu cuenta y establecer tu contraseña, abre este enlace:\n"
                                    f"{enlace_activacion}\n\n"
                                    "Por seguridad, el enlace vence en una hora. "
                                    "Si no solicitaste esta cuenta, puedes ignorar este correo.\n\n"
                                    "Equipo EnvíoMX."
                                )
                                if not enviar_correo(
                                    correo,
                                    "Activa tu cuenta de EnvíoMX",
                                    cuerpo_activacion
                                ):
                                    current_app.logger.warning(
                                        "No se pudo enviar el enlace de activación a %s.",
                                        correo
                                    )

                            resultado = {
                                "folio": folio,
                                "nombre_servicio": servicio["nombre"],
                                "importe_estimado": servicio["precio_base"]
                            }

                    except Exception:
                        db.session.rollback()
                        current_app.logger.exception(
                            "Error al registrar la cotización"
                        )

                        error = (
                            "No se pudo guardar la solicitud. "
                            "Revisa la terminal de Flask."
                        )

    return render_template(
        "cotizar.html",
        servicios=servicios,
        error=error,
        resultado=resultado,
        datos=request.form,
        servicio_seleccionado=servicio_seleccionado
    )


@cotizaciones_bp.route("/cotizaciones")
@requiere_sesion(
    "analista",
    "gerente",
    "administrador"
)
def historial_cotizaciones():
    consulta = text("""
        SELECT
            c.id_cotizacion,
            c.folio,
            u.nombre_completo,
            u.correo,
            s.nombre AS servicio,
            c.importe_estimado,
            c.estado,
            c.fecha_creacion
        FROM cotizaciones AS c
        JOIN clientes AS cl
            ON c.id_cliente = cl.id_cliente
        JOIN usuarios AS u
            ON cl.id_usuario = u.id_usuario
        JOIN servicios AS s
            ON c.id_servicio = s.id_servicio
        ORDER BY c.fecha_creacion DESC
    """)

    cotizaciones = db.session.execute(
        consulta
    ).mappings().all()

    return render_template(
        "historial.html",
        cotizaciones=cotizaciones
    )


@cotizaciones_bp.route("/cotizaciones/<int:id_cotizacion>")
@requiere_sesion()
def detalle_cotizacion(id_cotizacion):
    consulta = text("""
        SELECT
            c.id_cotizacion,
            c.folio,
            c.origen_direccion,
            c.origen_ciudad,
            c.origen_estado,
            c.origen_cp,
            c.destino_direccion,
            c.destino_ciudad,
            c.destino_estado,
            c.destino_cp,
            c.peso_kg,
            c.largo_cm,
            c.ancho_cm,
            c.alto_cm,
            c.importe_estimado,
            c.estado,
            c.notas,
            c.fecha_creacion,
            c.id_cliente,
            c.id_vendedor,
            cl.id_usuario,
            u.nombre_completo,
            u.correo,
            u.telefono,
            s.nombre AS servicio,
            s.tiempo_estimado_dias
        FROM cotizaciones AS c
        JOIN clientes AS cl
            ON c.id_cliente = cl.id_cliente
        JOIN usuarios AS u
            ON cl.id_usuario = u.id_usuario
        JOIN servicios AS s
            ON c.id_servicio = s.id_servicio
        WHERE c.id_cotizacion = :id
    """)

    cotizacion = db.session.execute(
        consulta,
        {"id": id_cotizacion}
    ).mappings().first()

    if cotizacion is None:
        return "Cotización no encontrada.", 404

    rol = session.get("rol")

    roles_internos = (
    "analista",
    "gerente",
    "administrador"
)
    if rol == "cliente":
        if cotizacion["id_usuario"] != session["id_usuario"]:
            return "No tienes permiso para consultar esta cotización.", 403

    elif rol == "vendedor_especialista":
        if cotizacion["id_vendedor"] != session["id_usuario"]:
            return "Esta cotización no está asignada a tu cuenta.", 403

    elif rol not in roles_internos:
        return "No tienes permiso para consultar esta cotización.", 403
    
    return render_template(
        "detalle_cotizacion.html",
        cotizacion=cotizacion
    )


@cotizaciones_bp.route("/mis-cotizaciones")
@requiere_sesion("cliente")
def mis_cotizaciones():
    consulta = text("""
        SELECT
            c.id_cotizacion,
            c.folio,
            s.nombre AS servicio,
            c.importe_estimado,
            c.estado,
            c.fecha_creacion
        FROM cotizaciones AS c
        JOIN clientes AS cl
            ON c.id_cliente = cl.id_cliente
        JOIN servicios AS s
            ON c.id_servicio = s.id_servicio
        WHERE cl.id_usuario = :id_usuario
        ORDER BY c.fecha_creacion DESC
    """)

    cotizaciones = db.session.execute(
        consulta,
        {"id_usuario": session["id_usuario"]}
    ).mappings().all()

    return render_template(
        "mis_cotizaciones.html",
        cotizaciones=cotizaciones
    )


@cotizaciones_bp.route(
    "/mis-cotizaciones/<int:id_cotizacion>/decision",
    methods=["POST"]
)
@requiere_sesion("cliente")
def decidir_cotizacion(id_cotizacion):

    decision = request.form.get("decision", "").strip()

    # Solo se permiten estas dos decisiones.
    if decision not in ("aceptada", "rechazada"):
        flash("La decisión seleccionada no es válida.", "error")
        return redirect(url_for("cotizaciones.mis_cotizaciones"))

    id_usuario = session["id_usuario"]

    # Comprobar que la cotización pertenece al cliente
    # y que ya fue enviada por el vendedor.
    consulta = text("""
        SELECT c.id_cotizacion
        FROM cotizaciones AS c
        JOIN clientes AS cl
            ON c.id_cliente = cl.id_cliente
        WHERE c.id_cotizacion = :id_cotizacion
          AND cl.id_usuario = :id_usuario
          AND c.estado = 'enviada'
    """)

    cotizacion = db.session.execute(
        consulta,
        {
            "id_cotizacion": id_cotizacion,
            "id_usuario": id_usuario
        }
    ).first()

    if cotizacion is None:
        flash(
            "La cotización no existe, no pertenece a tu cuenta "
            "o todavía no está disponible para decidir.",
            "error"
        )

        return redirect(url_for("cotizaciones.mis_cotizaciones"))
    
    # Registrar la decisión del cliente.
    db.session.execute(
    text("""
        INSERT INTO historial_estados_cotizacion (
            id_cotizacion,
            id_usuario,
            estado_anterior,
            estado_nuevo
        )
        VALUES (
            :id_cotizacion,
            :id_usuario,
            'enviada',
            :estado_nuevo
        )
    """),
    {
        "id_cotizacion": id_cotizacion,
        "id_usuario": id_usuario,
        "estado_nuevo": decision
    }
)

    # Actualizar únicamente la cotización validada.
    actualizacion = text("""
        UPDATE cotizaciones AS c
        JOIN clientes AS cl
            ON c.id_cliente = cl.id_cliente
        SET c.estado = :decision
        WHERE c.id_cotizacion = :id_cotizacion
          AND cl.id_usuario = :id_usuario
          AND c.estado = 'enviada'
    """)

    db.session.execute(
        actualizacion,
        {
            "decision": decision,
            "id_cotizacion": id_cotizacion,
            "id_usuario": id_usuario
        }
    )

    db.session.commit()

    if decision == "aceptada":
        flash(
            "Has aceptado la cotización correctamente.",
            "correcto"
        )
    else:
        flash(
            "Has rechazado la cotización.",
            "correcto"
        )

    return redirect(url_for("cotizaciones.mis_cotizaciones"))


@cotizaciones_bp.route(
    "/cotizaciones/<int:id_cotizacion>/enviar",
    methods=["POST"]
)
@requiere_sesion("vendedor_especialista")
def enviar_cotizacion(id_cotizacion):

    id_vendedor = session["id_usuario"]

    # Verificar que la cotización exista,
    # esté asignada al vendedor y siga solicitada.
    consulta = text("""
        SELECT
            c.id_cotizacion,
            c.folio,
            u.nombre_completo AS nombre_cliente,
            u.correo,
            s.nombre AS servicio
        FROM cotizaciones AS c
        JOIN clientes AS cl
            ON c.id_cliente = cl.id_cliente
        JOIN usuarios AS u
            ON cl.id_usuario = u.id_usuario
        JOIN servicios AS s
            ON c.id_servicio = s.id_servicio
        WHERE c.id_cotizacion = :id_cotizacion
          AND c.id_vendedor = :id_vendedor
          AND c.estado = 'solicitada'
    """)

    cotizacion = db.session.execute(
        consulta,
        {
            "id_cotizacion": id_cotizacion,
            "id_vendedor": id_vendedor
        }
    ).mappings().first()

    if cotizacion is None:
        flash(
            "La cotización no existe, no está asignada a tu cuenta "
            "o ya fue procesada.",
            "error"
        )

        return redirect(url_for("asignaciones.mis_asignaciones"))
    # Registrar el cambio de estado.
    db.session.execute(
    text("""
        INSERT INTO historial_estados_cotizacion (
            id_cotizacion,
            id_usuario,
            estado_anterior,
            estado_nuevo
        )
        VALUES (
            :id_cotizacion,
            :id_usuario,
            'solicitada',
            'enviada'
        )
    """),
    {
        "id_cotizacion": id_cotizacion,
        "id_usuario": id_vendedor
    }
)
    # Cambiar el estado a enviada.
    actualizacion = text("""
        UPDATE cotizaciones
        SET estado = 'enviada'
        WHERE id_cotizacion = :id_cotizacion
          AND id_vendedor = :id_vendedor
          AND estado = 'solicitada'
    """)

    db.session.execute(
        actualizacion,
        {
            "id_cotizacion": id_cotizacion,
            "id_vendedor": id_vendedor
        }
    )

    db.session.commit()

    # Avisar al cliente que la cotización ya está disponible en su cuenta.
    cuerpo_correo = (
        f"Hola {cotizacion['nombre_cliente']},\n\n"
        "Tenemos buenas noticias: un vendedor de EnvíoMX ha preparado "
        "y enviado tu cotización.\n\n"
        f"Folio: {cotizacion['folio']}\n"
        f"Servicio: {cotizacion['servicio']}\n\n"
        "Inicia sesión en EnvíoMX y entra en la sección 'Mis cotizaciones' "
        "para consultar el estado y los detalles de tu cotización.\n\n"
        "Gracias por utilizar EnvíoMX."
    )

    if not enviar_correo(
        cotizacion["correo"],
        f"Tu cotización está disponible - {cotizacion['folio']}",
        cuerpo_correo
    ):
        current_app.logger.warning(
            "La cotización %s se marcó como enviada, pero no se pudo "
            "notificar al cliente por correo.",
            cotizacion["folio"]
        )

    flash(
        "La cotización se marcó como enviada correctamente.",
        "correcto"
    )

    return redirect(url_for("asignaciones.mis_asignaciones"))


@cotizaciones_bp.route("/cotizaciones/<int:id_cotizacion>/historial")
@requiere_sesion(
    "analista",
    "gerente",
    "administrador"
)
def historial_cotizacion(id_cotizacion):

    consulta = text("""
        SELECT
            h.estado_anterior,
            h.estado_nuevo,
            h.fecha_cambio,
            u.nombre_completo AS usuario
        FROM historial_estados_cotizacion AS h
        JOIN usuarios AS u
            ON h.id_usuario = u.id_usuario
        WHERE h.id_cotizacion = :id_cotizacion
        ORDER BY h.fecha_cambio ASC
    """)

    historial = db.session.execute(
        consulta,
        {"id_cotizacion": id_cotizacion}
    ).mappings().all()

    return render_template(
        "historial_cotizacion.html",
        historial=historial,
        id_cotizacion=id_cotizacion
    )
