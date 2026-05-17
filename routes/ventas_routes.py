from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from database.ventas_dao import VentasDAO
from database.productos_dao import ProductosDAO
from utils.auth import login_requerido

ventas_bp = Blueprint('ventas', __name__, url_prefix='/ventas')

TIPOS_PAGO_VALIDOS = {'efectivo', 'tarjeta', 'yape', 'plin'}

@ventas_bp.route('/')
@login_requerido
def index():
    productos = ProductosDAO.get_all(solo_activos=True)
    ventas_hoy = VentasDAO.get_ventas()
    return render_template('ventas.html', productos=productos, ventas=ventas_hoy)


@ventas_bp.route('/registrar', methods=['POST'])
@login_requerido
def registrar():
    import json
    mesa = request.form.get('mesa')
    items_json = request.form.get('items')
    tipo_pago = request.form.get('tipo_pago', 'efectivo')

    if tipo_pago not in TIPOS_PAGO_VALIDOS:
        tipo_pago = 'efectivo'

    if not mesa or not items_json:
        flash('Datos incompletos.', 'danger')
        return redirect(url_for('ventas.index'))

    items = json.loads(items_json)
    if not items:
        flash('Agrega al menos un producto.', 'danger')
        return redirect(url_for('ventas.index'))

    total = sum(i['subtotal'] for i in items)
    VentasDAO.registrar_venta(mesa, total, session['usuario_id'], items, tipo_pago)

    labels = {'efectivo': 'Efectivo', 'tarjeta': 'Tarjeta', 'yape': 'Yape', 'plin': 'Plin'}
    flash(f'Venta registrada — Total: S/ {total:.2f} — Pago: {labels[tipo_pago]}', 'success')
    return redirect(url_for('ventas.index'))


@ventas_bp.route('/api/productos')
@login_requerido
def api_productos():
    productos = ProductosDAO.get_all(solo_activos=True)
    return jsonify(productos)

@ventas_bp.route('/eliminar/<int:venta_id>', methods=['POST'])
@login_requerido
def eliminar(venta_id):
    if session.get('rol') != 'admin':
        flash('Solo el administrador puede eliminar ventas.', 'danger')
        return redirect(url_for('ventas.index'))

    venta = VentasDAO.get_by_id(venta_id)
    if not venta:
        flash('Venta no encontrada.', 'danger')
        return redirect(url_for('ventas.index'))

    from datetime import datetime, timezone, timedelta
    zona_peru = timezone(timedelta(hours=-5))
    hoy_peru = datetime.now(zona_peru).date()
    fecha_venta = venta['fecha']
    
    # Si la fecha no tiene zona horaria, la tratamos como UTC y convertimos
    if fecha_venta.tzinfo is None:
        fecha_venta = fecha_venta.replace(tzinfo=timezone.utc).astimezone(zona_peru).date()
    else:
        fecha_venta = fecha_venta.astimezone(zona_peru).date()

    if fecha_venta != hoy_peru:
        flash('Solo se pueden eliminar ventas realizadas el mismo día.', 'danger')
        return redirect(url_for('ventas.index'))

    VentasDAO.eliminar(venta_id)
    flash(f'Venta #{venta_id} eliminada correctamente.', 'success')
    return redirect(url_for('ventas.index'))

@ventas_bp.route('/detalle/<int:venta_id>')
@login_requerido
def detalle(venta_id):
    venta = VentasDAO.get_by_id(venta_id)
    if not venta:
        return jsonify({'error': 'Venta no encontrada'}), 404
    items = VentasDAO.get_detalle(venta_id)
    return jsonify({
        'venta': {
            'id': venta['id'],
            'numero_mesa': venta['numero_mesa'],
            'total': float(venta['total']),
            'tipo_pago': venta['tipo_pago'],
            'fecha': venta['fecha'].strftime('%d/%m/%Y %H:%M')
        },
        'items': [
            {
                'producto': i['producto'],
                'cantidad': i['cantidad'],
                'precio_unitario': float(i['precio_unitario']),
                'subtotal': float(i['subtotal'])
            } for i in items
        ]
    })