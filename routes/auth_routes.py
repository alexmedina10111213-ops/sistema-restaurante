from flask import Blueprint, render_template, request, session, redirect, url_for
import bcrypt
from database.usuarios_dao import UsuariosDAO

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if 'usuario_id' in session:
        if session.get('rol') == 'admin':
            return redirect(url_for('dashboard.index'))
        return redirect(url_for('ventas.index'))

    error = None
    bienvenida = None

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').encode()

        usuario = UsuariosDAO.get_by_username(username)
        if usuario and usuario['activo'] and bcrypt.checkpw(password, usuario['password'].encode()):
            session['usuario_id'] = usuario['id']
            session['nombre']     = usuario['nombre']
            session['rol']        = usuario['rol']
            session['username']   = usuario['username']
            session.modified      = True   # fuerza escritura inmediata a disco

            if usuario['rol'] == 'admin':
                return redirect(url_for('dashboard.index'))
            return redirect(url_for('ventas.index'))

        error = 'Credenciales incorrectas o usuario inactivo.'

    return render_template('login.html', error=error)


@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('auth.login'))