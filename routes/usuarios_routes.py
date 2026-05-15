from flask import Blueprint, render_template, request, redirect, url_for, flash
import bcrypt
from database.usuarios_dao import UsuariosDAO
from utils.auth import login_requerido, solo_admin
from utils.validators import validar_usuario

usuarios_bp = Blueprint('usuarios', __name__, url_prefix='/usuarios')

@usuarios_bp.route('/')
@login_requerido
@solo_admin
def index():
    usuarios = UsuariosDAO.get_all()
    return render_template('usuarios.html', usuarios=usuarios)

@usuarios_bp.route('/crear', methods=['POST'])
@login_requerido
@solo_admin
def crear():
    data = request.form.to_dict()
    errores = validar_usuario(data)
    if UsuariosDAO.get_by_username(data.get('username')):
        errores.append('El username ya está en uso.')
    if errores:
        for e in errores:
            flash(e, 'danger')
        return redirect(url_for('usuarios.index'))
    if not data.get('password'):
        flash('La contraseña es obligatoria.', 'danger')
        return redirect(url_for('usuarios.index'))
    hashed = bcrypt.hashpw(data['password'].encode(), bcrypt.gensalt()).decode()
    data['password'] = hashed
    UsuariosDAO.crear(data)
    flash('Usuario creado exitosamente.', 'success')
    return redirect(url_for('usuarios.index'))

@usuarios_bp.route('/editar/<int:uid>', methods=['POST'])
@login_requerido
@solo_admin
def editar(uid):
    data = request.form.to_dict()
    data['activo'] = 1 if data.get('activo') == 'on' else 0
    errores = validar_usuario(data)
    if errores:
        for e in errores:
            flash(e, 'danger')
        return redirect(url_for('usuarios.index'))
    UsuariosDAO.actualizar(uid, data)
    if data.get('password'):
        hashed = bcrypt.hashpw(data['password'].encode(), bcrypt.gensalt()).decode()
        UsuariosDAO.cambiar_password(uid, hashed)
    flash('Usuario actualizado.', 'success')
    return redirect(url_for('usuarios.index'))

@usuarios_bp.route('/eliminar/<int:uid>', methods=['POST'])
@login_requerido
@solo_admin
def eliminar(uid):
    from flask import session
    if uid == session.get('usuario_id'):
        flash('No puedes eliminarte a ti mismo.', 'danger')
        return redirect(url_for('usuarios.index'))
    UsuariosDAO.eliminar(uid)
    flash('Usuario eliminado.', 'success')
    return redirect(url_for('usuarios.index'))