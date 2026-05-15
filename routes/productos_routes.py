from flask import Blueprint, render_template, request, redirect, url_for, flash
from database.productos_dao import ProductosDAO
from utils.auth import login_requerido, solo_admin
from utils.validators import validar_producto

productos_bp = Blueprint('productos', __name__, url_prefix='/productos')

@productos_bp.route('/')
@login_requerido
@solo_admin
def index():
    productos = ProductosDAO.get_all()
    return render_template('productos.html', productos=productos)

@productos_bp.route('/crear', methods=['POST'])
@login_requerido
@solo_admin
def crear():
    data = request.form.to_dict()
    errores = validar_producto(data)
    if errores:
        for e in errores:
            flash(e, 'danger')
        return redirect(url_for('productos.index'))
    ProductosDAO.crear(data)
    flash('Producto creado exitosamente.', 'success')
    return redirect(url_for('productos.index'))

@productos_bp.route('/editar/<int:pid>', methods=['POST'])
@login_requerido
@solo_admin
def editar(pid):
    data = request.form.to_dict()
    data['activo'] = 1 if data.get('activo') == 'on' else 0
    errores = validar_producto(data)
    if errores:
        for e in errores:
            flash(e, 'danger')
        return redirect(url_for('productos.index'))
    ProductosDAO.actualizar(pid, data)
    flash('Producto actualizado.', 'success')
    return redirect(url_for('productos.index'))

@productos_bp.route('/eliminar/<int:pid>', methods=['POST'])
@login_requerido
@solo_admin
def eliminar(pid):
    eliminado = ProductosDAO.eliminar(pid)
    if eliminado:
        flash('Producto eliminado correctamente.', 'success')
    else:
        flash(
            'Este producto tiene ventas registradas y no puede eliminarse. '
            'Se desactivó para que no aparezca en el punto de venta.',
            'warning'
        )
    return redirect(url_for('productos.index'))