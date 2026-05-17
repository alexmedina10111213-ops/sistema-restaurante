import pymysql
from config.settings import DB_CONFIG

def get_connection():
    config = DB_CONFIG.copy()
    config['cursorclass'] = pymysql.cursors.DictCursor
    conn = pymysql.connect(**config)
    with conn.cursor() as cur:
        cur.execute("SET time_zone = '-05:00'")
    return conn

def init_db():
    """Crea la base de datos y todas las tablas si no existen."""
    conn = pymysql.connect(
        host=DB_CONFIG['host'],
        user=DB_CONFIG['user'],
        password=DB_CONFIG['password'],
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor
    )
    with conn.cursor() as cur:
        cur.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']} CHARACTER SET utf8mb4")
    conn.close()

    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nombre VARCHAR(100) NOT NULL,
                username VARCHAR(50) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL,
                rol ENUM('admin','empleado') DEFAULT 'empleado',
                activo TINYINT(1) DEFAULT 1,
                creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS productos (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nombre VARCHAR(100) NOT NULL,
                descripcion TEXT,
                precio DECIMAL(10,2) NOT NULL,
                categoria VARCHAR(50),
                activo TINYINT(1) DEFAULT 1,
                creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS ventas (
                id INT AUTO_INCREMENT PRIMARY KEY,
                numero_mesa INT NOT NULL,
                total DECIMAL(10,2) NOT NULL,
                tipo_pago ENUM('efectivo','tarjeta','yape','plin') DEFAULT 'efectivo',
                usuario_id INT,
                fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
            )
        """)
        cur.execute("""
            SELECT COUNT(*) as cnt
            FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = %s
              AND TABLE_NAME = 'ventas'
              AND COLUMN_NAME = 'tipo_pago'
        """, (DB_CONFIG['database'],))
        if cur.fetchone()['cnt'] == 0:
            cur.execute("""
                ALTER TABLE ventas
                ADD COLUMN tipo_pago ENUM('efectivo','tarjeta','yape','plin')
                DEFAULT 'efectivo' AFTER total
            """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS detalle_ventas (
                id INT AUTO_INCREMENT PRIMARY KEY,
                venta_id INT NOT NULL,
                producto_id INT NOT NULL,
                cantidad INT NOT NULL,
                precio_unitario DECIMAL(10,2) NOT NULL,
                subtotal DECIMAL(10,2) NOT NULL,
                FOREIGN KEY (venta_id) REFERENCES ventas(id),
                FOREIGN KEY (producto_id) REFERENCES productos(id)
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS egresos (
                id INT AUTO_INCREMENT PRIMARY KEY,
                descripcion VARCHAR(255) NOT NULL,
                monto DECIMAL(10,2) NOT NULL,
                categoria VARCHAR(100),
                usuario_id INT,
                fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
            )
        """)
    conn.commit()
    conn.close()
    _crear_admin_default()

def _crear_admin_default():
    """Crea el usuario admin si no existe."""
    import bcrypt
    from database.usuarios_dao import UsuariosDAO
    if not UsuariosDAO.get_by_username('admin'):
        hashed = bcrypt.hashpw('admin123'.encode(), bcrypt.gensalt()).decode()
        UsuariosDAO.crear({
            'nombre': 'Administrador',
            'username': 'admin',
            'password': hashed,
            'rol': 'admin'
        })