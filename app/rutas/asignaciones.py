"""Rutas de asignación de cotizaciones a vendedores."""
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from sqlalchemy import text
from ..extensions import db
from ..decoradores import requiere_sesion

asignaciones_bp = Blueprint("asignaciones", __name__)


@asignaciones_bp.route("/asignaciones")
@requiere_sesion("administrador")
def administrar_asignaciones():
    consulta_cotizaciones = text("""
        SELECT
            c.id_cotizacion,
            c.folio,
            u.nombre_completo AS cliente,
            s.nombre AS servicio,
            c.estado,
            c.id_vendedor,
            v.nombre_completo AS vendedor
        FROM cotizaciones AS c
        JOIN clientes AS cl
            ON c.id_cliente = cl.id_cliente
        JOIN usuarios AS u
            ON cl.id_usuario = u.id_usuario
        JOIN servicios AS s
            ON c.id_servicio = s.id_servicio
        LEFT JOIN usuarios AS v
            ON c.id_vendedor = v.id_usuario
        ORDER BY c.fecha_creacion DESC
    """)

    cotizaciones = db.session.execute(
        consulta_cotizaciones
    ).mappings().all()

    consulta_vendedores = text("""
        SELECT u.id_usuario, u.nombre_completo
        FROM usuarios AS u
        JOIN roles AS r ON u.id_rol = r.id_rol
        WHERE r.nombre_rol = 'vendedor_especialista'
          AND u.estado_cuenta = 'activa'
        ORDER BY u.nombre_completo
    """)

    vendedores = db.session.execute(
        consulta_vendedores
    ).mappings().all()

    return render_template(
        "asignaciones.html",
        cotizaciones=cotizaciones,
        vendedores=vendedores
    )


@asignaciones_bp.route(
    "/cotizaciones/<int:id_cotizacion>/asignar",
    methods=["POST"]
)
@requiere_sesion("administrador")
def asignar_vendedor(id_cotizacion):
    vendedor_form = request.form.get("id_vendedor", "").strip()

    if not vendedor_form.isdigit():
        return "Selecciona un vendedor válido.", 400

    id_vendedor = int(vendedor_form)

    consulta = text("""
        SELECT u.id_usuario
        FROM usuarios AS u
        JOIN roles AS r ON u.id_rol = r.id_rol
        WHERE u.id_usuario = :id
          AND r.nombre_rol = 'vendedor_especialista'
          AND u.estado_cuenta = 'activa'
    """)

    vendedor = db.session.execute(
        consulta,
        {"id": id_vendedor}
    ).first()

    if vendedor is None:
        return "El vendedor no existe o no está activo.", 400

    cotizacion = db.session.execute(
        text("""
            SELECT id_cotizacion
            FROM cotizaciones
            WHERE id_cotizacion = :id
        """),
        {"id": id_cotizacion}
    ).first()

    if cotizacion is None:
        return "Cotización no encontrada.", 404

    db.session.execute(
        text("""
            UPDATE cotizaciones
            SET id_vendedor = :vendedor
            WHERE id_cotizacion = :cotizacion
        """),
        {
            "vendedor": id_vendedor,
            "cotizacion": id_cotizacion
        }
    )

    db.session.commit()

    flash("Vendedor asignado correctamente.", "correcto")
    return redirect(url_for("asignaciones.administrar_asignaciones"))


@asignaciones_bp.route("/mis-asignaciones")
@requiere_sesion("vendedor_especialista")
def mis_asignaciones():
    consulta = text("""
        SELECT
            c.id_cotizacion,
            c.folio,
            u.nombre_completo AS cliente,
            s.nombre AS servicio,
            c.estado,
            c.fecha_creacion
        FROM cotizaciones AS c
        JOIN clientes AS cl
            ON c.id_cliente = cl.id_cliente
        JOIN usuarios AS u
            ON cl.id_usuario = u.id_usuario
        JOIN servicios AS s
            ON c.id_servicio = s.id_servicio
        WHERE c.id_vendedor = :id_vendedor
        ORDER BY c.fecha_creacion DESC
    """)

    cotizaciones = db.session.execute(
        consulta,
        {"id_vendedor": session["id_usuario"]}
    ).mappings().all()

    return render_template(
        "mis_asignaciones.html",
        cotizaciones=cotizaciones
    )
