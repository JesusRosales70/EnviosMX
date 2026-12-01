"""Rutas del panel administrativo y reportes."""
from io import BytesIO
from datetime import datetime
from flask import Blueprint, render_template, request, send_file
from sqlalchemy import text
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from ..extensions import db
from ..decoradores import requiere_sesion

administracion_bp = Blueprint("administracion", __name__)


@administracion_bp.route("/panel-administrativo")
@requiere_sesion("administrador")
def panel_administrativo():

    # Total de cotizaciones.
    total_cotizaciones = db.session.execute(
        text("""
            SELECT COUNT(*)
            FROM cotizaciones
        """)
    ).scalar()

    # Cotizaciones agrupadas por estado.
    consulta_estados = text("""
        SELECT estado, COUNT(*) AS cantidad
        FROM cotizaciones
        GROUP BY estado
    """)

    resultados_estados = db.session.execute(
        consulta_estados
    ).mappings().all()

    # Inicializar todos los estados en cero.
    cotizaciones_por_estado = {
        "solicitada": 0,
        "enviada": 0,
        "aceptada": 0,
        "rechazada": 0,
        "vencida": 0
    }

    # Agregar los resultados obtenidos de MySQL.
    for resultado in resultados_estados:
        cotizaciones_por_estado[resultado["estado"]] = (
            resultado["cantidad"]
        )

    # Cotizaciones sin vendedor asignado.
    pendientes_asignacion = db.session.execute(
        text("""
            SELECT COUNT(*)
            FROM cotizaciones
            WHERE id_vendedor IS NULL
              AND estado = 'solicitada' 
        """)
    ).scalar()

    # Total de clientes registrados.
    total_clientes = db.session.execute(
        text("""
            SELECT COUNT(*)
            FROM usuarios AS u
            JOIN roles AS r
                ON u.id_rol = r.id_rol
            WHERE r.nombre_rol = 'cliente'
        """)
    ).scalar()

    # Vendedores especialistas activos.
    vendedores_activos = db.session.execute(
        text("""
            SELECT COUNT(*)
            FROM usuarios AS u
            JOIN roles AS r
                ON u.id_rol = r.id_rol
            WHERE r.nombre_rol = 'vendedor_especialista'
              AND u.estado_cuenta = 'activa'
        """)
    ).scalar()

    # Obtener las últimas cinco cotizaciones.
    consulta_recientes = text("""
        SELECT
            c.id_cotizacion,
            c.folio,
            u.nombre_completo AS cliente,
            s.nombre AS servicio,
            c.estado,
            c.fecha_creacion,
            c.id_vendedor
        FROM cotizaciones AS c
        JOIN clientes AS cl
            ON c.id_cliente = cl.id_cliente
        JOIN usuarios AS u
            ON cl.id_usuario = u.id_usuario
        JOIN servicios AS s
            ON c.id_servicio = s.id_servicio
        ORDER BY c.fecha_creacion DESC
        LIMIT 5
    """)

    # Filtros del panel administrativo.
    fecha_inicio = request.args.get("fecha_inicio", "").strip()
    fecha_fin = request.args.get("fecha_fin", "").strip()
    estado_filtro = request.args.get("estado", "").strip()

    # Validar el estado seleccionado.
    estados_validos = [
        "solicitada",
        "enviada",
        "aceptada",
        "rechazada",
        "vencida"
    ]

    if estado_filtro not in estados_validos:
        estado_filtro = ""

    # Construir la consulta de cotizaciones recientes.
    consulta_recientes = """
        SELECT
            c.id_cotizacion,
            c.folio,
            u.nombre_completo AS cliente,
            s.nombre AS servicio,
            c.estado,
            c.fecha_creacion,
            c.id_vendedor
        FROM cotizaciones c
        INNER JOIN clientes cl
            ON c.id_cliente = cl.id_cliente
        INNER JOIN usuarios u
            ON cl.id_usuario = u.id_usuario
        INNER JOIN servicios s
            ON c.id_servicio = s.id_servicio
        WHERE 1 = 1
    """

    parametros_recientes = {}

    if fecha_inicio:
        consulta_recientes += """
            AND DATE(c.fecha_creacion) >= :fecha_inicio
        """
        parametros_recientes["fecha_inicio"] = fecha_inicio

    if fecha_fin:
        consulta_recientes += """
            AND DATE(c.fecha_creacion) <= :fecha_fin
        """
        parametros_recientes["fecha_fin"] = fecha_fin

    if estado_filtro:
        consulta_recientes += """
            AND c.estado = :estado
        """
        parametros_recientes["estado"] = estado_filtro

    consulta_recientes += """
        ORDER BY c.fecha_creacion DESC
        LIMIT 20
    """

    cotizaciones_recientes = db.session.execute(
        text(consulta_recientes),
        parametros_recientes
    ).mappings().all()
    
    # Cotizaciones registradas durante los últimos seis meses.
    consulta_mensual = text("""
        SELECT
            DATE_FORMAT(fecha_creacion, '%Y-%m') AS mes,
            COUNT(*) AS cantidad
        FROM cotizaciones
        WHERE fecha_creacion >= DATE_SUB(
            DATE_FORMAT(CURDATE(), '%Y-%m-01'),
            INTERVAL 5 MONTH
        )
        GROUP BY DATE_FORMAT(fecha_creacion, '%Y-%m')
        ORDER BY mes ASC
    """)

    resultados_mensuales = db.session.execute(
        consulta_mensual
    ).mappings().all()

    meses = [
        resultado["mes"]
        for resultado in resultados_mensuales
    ]

    cantidades_mensuales = [
        resultado["cantidad"]
        for resultado in resultados_mensuales
    ]    

    return render_template(
        "panel_administrativo.html",
        total_cotizaciones=total_cotizaciones,
        cotizaciones_por_estado=cotizaciones_por_estado,
        pendientes_asignacion=pendientes_asignacion,
        total_clientes=total_clientes,
        vendedores_activos=vendedores_activos,
        cotizaciones_recientes=cotizaciones_recientes,
        meses=meses,
        cantidades_mensuales=cantidades_mensuales,
        fecha_inicio=fecha_inicio,
        fecha_fin=fecha_fin,
        estado_filtro=estado_filtro
    )


@administracion_bp.route("/panel-administrativo/exportar-excel")
@requiere_sesion("administrador")
def exportar_cotizaciones_excel():

    # Obtener filtros enviados desde el panel.
    fecha_inicio = request.args.get("fecha_inicio", "").strip()
    fecha_fin = request.args.get("fecha_fin", "").strip()
    estado_filtro = request.args.get("estado", "").strip()

    estados_validos = [
        "solicitada",
        "enviada",
        "aceptada",
        "rechazada",
        "vencida"
    ]

    # Validar fechas.
    try:
        if fecha_inicio:
            datetime.strptime(fecha_inicio, "%Y-%m-%d")

        if fecha_fin:
            datetime.strptime(fecha_fin, "%Y-%m-%d")

    except ValueError:
        return "Formato de fecha inválido.", 400

    # Validar que la fecha inicial no sea posterior a la final.
    if fecha_inicio and fecha_fin and fecha_inicio > fecha_fin:
        return "La fecha inicial no puede ser posterior a la fecha final.", 400

    if estado_filtro not in estados_validos:
        estado_filtro = ""

    # Consulta de cotizaciones.
    consulta = """
        SELECT
            c.folio,
            cliente.nombre_completo AS cliente,
            s.nombre AS servicio,
            c.origen_ciudad,
            c.origen_estado,
            c.destino_ciudad,
            c.destino_estado,
            c.peso_kg,
            c.importe_estimado,
            c.estado,
            c.fecha_creacion,
            vendedor.nombre_completo AS vendedor
        FROM cotizaciones c
        INNER JOIN clientes cl
            ON c.id_cliente = cl.id_cliente
        INNER JOIN usuarios cliente
            ON cl.id_usuario = cliente.id_usuario
        INNER JOIN servicios s
            ON c.id_servicio = s.id_servicio
        LEFT JOIN usuarios vendedor
            ON c.id_vendedor = vendedor.id_usuario
        WHERE 1 = 1
    """

    parametros = {}

    if fecha_inicio:
        consulta += """
            AND DATE(c.fecha_creacion) >= :fecha_inicio
        """
        parametros["fecha_inicio"] = fecha_inicio

    if fecha_fin:
        consulta += """
            AND DATE(c.fecha_creacion) <= :fecha_fin
        """
        parametros["fecha_fin"] = fecha_fin

    if estado_filtro:
        consulta += """
            AND c.estado = :estado
        """
        parametros["estado"] = estado_filtro

    consulta += """
        ORDER BY c.fecha_creacion DESC
    """

    resultados = db.session.execute(
        text(consulta),
        parametros
    ).mappings().all()

    # Crear libro de Excel.
    libro = Workbook()
    hoja = libro.active
    hoja.title = "Cotizaciones"

    # Encabezados.
    encabezados = [
        "Folio",
        "Cliente",
        "Servicio",
        "Ciudad origen",
        "Estado origen",
        "Ciudad destino",
        "Estado destino",
        "Peso (kg)",
        "Importe estimado",
        "Estado",
        "Fecha de creación",
        "Vendedor asignado"
    ]

    hoja.append(encabezados)

    # Estilo de encabezados.
    for celda in hoja[1]:
        celda.font = Font(
            bold=True,
            color="FFFFFF"
        )

        celda.fill = PatternFill(
            fill_type="solid",
            fgColor="21618C"
        )

        celda.alignment = Alignment(
            horizontal="center",
            vertical="center"
        )

    # Agregar información.
    for cotizacion in resultados:

        hoja.append([
            cotizacion["folio"],
            cotizacion["cliente"],
            cotizacion["servicio"],
            cotizacion["origen_ciudad"],
            cotizacion["origen_estado"],
            cotizacion["destino_ciudad"],
            cotizacion["destino_estado"],
            float(cotizacion["peso_kg"]),
            float(cotizacion["importe_estimado"]),
            cotizacion["estado"],
            cotizacion["fecha_creacion"].strftime("%Y-%m-%d %H:%M:%S")
                if cotizacion["fecha_creacion"] else "",
            cotizacion["vendedor"] or "Sin asignar"
        ])

    # Formato de columnas numéricas.
    for fila in range(2, hoja.max_row + 1):
        hoja.cell(row=fila, column=8).number_format = '0.00'
        hoja.cell(row=fila, column=9).number_format = '$#,##0.00'

    # Ajustar ancho de columnas.
    for columna in hoja.columns:
        letra = columna[0].column_letter

        ancho_maximo = max(
            len(str(celda.value or ""))
            for celda in columna
        )

        hoja.column_dimensions[letra].width = min(
            ancho_maximo + 3,
            35
        )

    # Mejorar navegación en Excel.
    hoja.freeze_panes = "A2"
    hoja.auto_filter.ref = hoja.dimensions

    # Crear archivo en memoria.
    archivo = BytesIO()
    libro.save(archivo)
    archivo.seek(0)

    # Nombre del archivo.
    nombre_archivo = (
        f"reporte_cotizaciones_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    )

    return send_file(
        archivo,
        as_attachment=True,
        download_name=nombre_archivo,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )


@administracion_bp.route("/panel-administrativo/desempeno-vendedores")
@requiere_sesion("administrador")
def reporte_desempeno_vendedores():

    consulta = text("""
        SELECT
            u.id_usuario,
            u.nombre_completo,
            u.correo,

            COUNT(c.id_cotizacion) AS total_asignadas,

            COALESCE(
                SUM(
                    CASE
                        WHEN c.estado = 'solicitada' THEN 1
                        ELSE 0
                    END
                ), 0
            ) AS solicitadas,

            COALESCE(
                SUM(
                    CASE
                        WHEN c.estado = 'enviada' THEN 1
                        ELSE 0
                    END
                ), 0
            ) AS enviadas,

            COALESCE(
                SUM(
                    CASE
                        WHEN c.estado = 'aceptada' THEN 1
                        ELSE 0
                    END
                ), 0
            ) AS aceptadas,

            COALESCE(
                SUM(
                    CASE
                        WHEN c.estado = 'rechazada' THEN 1
                        ELSE 0
                    END
                ), 0
            ) AS rechazadas,

            COALESCE(
                SUM(
                    CASE
                        WHEN c.estado = 'vencida' THEN 1
                        ELSE 0
                    END
                ), 0
            ) AS vencidas,

            COALESCE(
                ROUND(
                    100.0 * SUM(
                        CASE
                            WHEN c.estado = 'aceptada' THEN 1
                            ELSE 0
                        END
                    ) /
                    NULLIF(
                        SUM(
                            CASE
                                WHEN c.estado IN ('aceptada', 'rechazada')
                                THEN 1
                                ELSE 0
                            END
                        ), 0
                    ),
                    2
                ),
                0
            ) AS tasa_aceptacion

        FROM usuarios u

        INNER JOIN roles r
            ON u.id_rol = r.id_rol

        LEFT JOIN cotizaciones c
            ON u.id_usuario = c.id_vendedor

        WHERE
            r.nombre_rol = 'vendedor_especialista'
            AND u.estado_cuenta = 'activa'

        GROUP BY
            u.id_usuario,
            u.nombre_completo,
            u.correo

        ORDER BY
            tasa_aceptacion DESC,
            total_asignadas DESC
    """)

    vendedores = db.session.execute(
        consulta
    ).mappings().all()

    return render_template(
        "desempeno_vendedores.html",
        vendedores=vendedores
    )
