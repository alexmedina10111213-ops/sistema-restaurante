import os
os.environ['TZ'] = 'America/Lima'

from flask import Flask, redirect, url_for, session
from flask_session import Session
from config.settings import SECRET_KEY

app = Flask(__name__)
app.secret_key = SECRET_KEY
app.config['SESSION_TYPE'] = 'filesystem'
Session(app)

from routes.auth_routes import auth_bp
from routes.ventas_routes import ventas_bp
from routes.productos_routes import productos_bp
from routes.usuarios_routes import usuarios_bp
from routes.egresos_routes import egresos_bp
from routes.dashboard_routes import dashboard_bp

app.register_blueprint(auth_bp)
app.register_blueprint(ventas_bp)
app.register_blueprint(productos_bp)
app.register_blueprint(usuarios_bp)
app.register_blueprint(egresos_bp)
app.register_blueprint(dashboard_bp)

@app.template_filter('enumerate')
def enumerate_filter(iterable):
    return enumerate(iterable)

@app.route('/')
def index():
    if 'usuario_id' in session:
        if session.get('rol') == 'admin':
            return redirect(url_for('dashboard.index'))
        return redirect(url_for('ventas.index'))
    return redirect(url_for('auth.login'))

from database.connection import init_db
init_db()

if __name__ == '__main__':
    print("✅ Base de datos iniciada")
    print("🚀 Servidor en http://localhost:5000")
    print("👤 Usuario: admin | Contraseña: admin123")
    app.run(debug=True, port=5000)