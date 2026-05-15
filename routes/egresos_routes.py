from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from database.egresos_dao import EgresosDAO
from utils.auth import login_requerido, solo_admin
from utils.validators import validar_egreso
from config.settings import CATEGORIAS_EGRESOS

egresos_bp = Blueprint('egresos', __name__, url_prefix='/egresos')

@egresos_bp.route('/')
@login_requerido
@solo_admin
def index():
    fecha_inicio = request.args.get('fecha_inicio')
    fecha_fin = request.args.get('fecha_fin')
    egresos = EgresosDAO.get_all(fecha_inicio, fecha_fin)
    return render_template('egresos.html', egresos=egresos,
                           categorias=CATEGORIAS_EGRESOS,
                           fecha_inicio=fecha_inicio, fecha_fin=fecha_fin)

@egresos_bp.route('/crear', methods=['POST'])
@login_requerido
@solo_admin
def crear():
    data = request.form.to_dict()
    data['usuario_id'] = session['usuario_id']
    errores = validar_egreso(data)
    if errores:
        for e in errores:
            flash(e, 'danger')
        return redirect(url_for('egresos.index'))
    EgresosDAO.crear(data)
    flash('Egreso registrado.', 'success')
    return redirect(url_for('egresos.index'))

@egresos_bp.route('/editar/<int:eid>', methods=['POST'])
@login_requerido
@solo_admin
def editar(eid):
    data = request.form.to_dict()
    errores = validar_egreso(data)
    if errores:
        for e in errores:
            flash(e, 'danger')
        return redirect(url_for('egresos.index'))
    EgresosDAO.actualizar(eid, data)
    flash('Egreso actualizado.', 'success')
    return redirect(url_for('egresos.index'))

@egresos_bp.route('/eliminar/<int:eid>', methods=['POST'])
@login_requerido
@solo_admin
def eliminar(eid):
    EgresosDAO.eliminar(eid)
    flash('Egreso eliminado.', 'success')
    return redirect(url_for('egresos.index'))