from flask import Blueprint, render_template, jsonify, request
from database.ventas_dao import VentasDAO
from database.egresos_dao import EgresosDAO
from utils.auth import login_requerido, solo_admin
from datetime import datetime

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/')
@login_requerido
@solo_admin
def index():
    anio_actual = datetime.now().year
    mes_actual = datetime.now().month
    anios = VentasDAO.anios_disponibles()
    if not anios:
        anios = [anio_actual]

    return render_template('dashboard.html',
        anio_actual=anio_actual,
        mes_actual=mes_actual,
        anios=anios
    )


# ── API endpoints para el dashboard dinámico ────────────────────────────────

@dashboard_bp.route('/api/dashboard/kpis')
@login_requerido
@solo_admin
def api_kpis():
    anio = request.args.get('anio', datetime.now().year, type=int)
    mes = request.args.get('mes', None, type=int)

    totales = VentasDAO.totales_periodo(anio, mes)
    egresos_total = _egresos_periodo(anio, mes)

    return jsonify({
        'total_ventas': float(totales['total_ventas']),
        'num_ventas': totales['num_ventas'],
        'ticket_promedio': float(totales['ticket_promedio']),
        'venta_maxima': float(totales['venta_maxima']),
        'total_egresos': float(egresos_total),
        'balance': float(totales['total_ventas']) - float(egresos_total),
    })


@dashboard_bp.route('/api/dashboard/ventas-mensuales')
@login_requerido
@solo_admin
def api_ventas_mensuales():
    anio = request.args.get('anio', datetime.now().year, type=int)
    data = VentasDAO.ventas_mensuales(anio)
    meses = ['Ene','Feb','Mar','Abr','May','Jun','Jul','Ago','Sep','Oct','Nov','Dic']
    result = []
    for r in data:
        result.append({
            'mes': meses[int(r['mes']) - 1],
            'mes_num': int(r['mes']),
            'total_ventas': float(r['total_ventas']),
            'num_ventas': int(r['num_ventas']),
        })
    return jsonify(result)


@dashboard_bp.route('/api/dashboard/ventas-diarias')
@login_requerido
@solo_admin
def api_ventas_diarias():
    anio = request.args.get('anio', datetime.now().year, type=int)
    mes = request.args.get('mes', datetime.now().month, type=int)
    data = VentasDAO.ventas_diarias(anio, mes)
    result = [{
        'dia': int(r['dia']),
        'total_ventas': float(r['total_ventas']),
        'num_ventas': int(r['num_ventas']),
    } for r in data]
    return jsonify(result)


@dashboard_bp.route('/api/dashboard/tipo-pago')
@login_requerido
@solo_admin
def api_tipo_pago():
    anio = request.args.get('anio', datetime.now().year, type=int)
    mes = request.args.get('mes', None, type=int)
    data = VentasDAO.ventas_por_tipo_pago(anio, mes)
    labels_map = {
        'efectivo': 'Efectivo',
        'tarjeta': 'Tarjeta',
        'yape': 'Yape',
        'plin': 'Plin',
    }
    result = [{
        'tipo_pago': labels_map.get(r['tipo_pago'], r['tipo_pago']),
        'num_ventas': int(r['num_ventas']),
        'total_ventas': float(r['total_ventas']),
    } for r in data]
    return jsonify(result)


@dashboard_bp.route('/api/dashboard/categoria')
@login_requerido
@solo_admin
def api_categoria():
    anio = request.args.get('anio', datetime.now().year, type=int)
    mes = request.args.get('mes', None, type=int)
    data = VentasDAO.ventas_por_categoria(anio, mes)
    result = [{
        'categoria': r['categoria'],
        'total_ventas': float(r['total_ventas']),
        'total_unidades': int(r['total_unidades']),
    } for r in data]
    return jsonify(result)

@dashboard_bp.route('/api/dashboard/egresos-categoria')
@login_requerido
@solo_admin
def api_egresos_categoria():
    anio = request.args.get('anio', datetime.now().year, type=int)
    mes = request.args.get('mes', None, type=int)
    data = EgresosDAO.resumen_por_categoria(anio, mes)
    result = [{
        'categoria': r['categoria'] or 'Sin categoría',
        'total': float(r['total']),
    } for r in data]
    return jsonify(result)

@dashboard_bp.route('/api/dashboard/por-usuario')
@login_requerido
@solo_admin
def api_por_usuario():
    anio = request.args.get('anio', datetime.now().year, type=int)
    mes = request.args.get('mes', None, type=int)
    data = VentasDAO.ventas_por_usuario(anio, mes)
    result = [{
        'cajero': r['cajero'],
        'num_ventas': int(r['num_ventas']),
        'total_ventas': float(r['total_ventas']),
    } for r in data]
    return jsonify(result)


# Helper interno
def _egresos_periodo(anio, mes):
    from database.connection import get_connection
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            params = [anio]
            where = "WHERE YEAR(fecha) = %s"
            if mes:
                where += " AND MONTH(fecha) = %s"
                params.append(mes)
            cur.execute(f"SELECT COALESCE(SUM(monto),0) as total FROM egresos {where}", params)
            return cur.fetchone()['total']
    finally:
        conn.close()