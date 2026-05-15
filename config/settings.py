from dotenv import load_dotenv
import os

load_dotenv()

SECRET_KEY = os.getenv('SECRET_KEY', 'clave-secreta-local')

DB_CONFIG = {
    'host':     os.getenv('MYSQLHOST',     'localhost'),
    'user':     os.getenv('MYSQLUSER',     'root'),
    'password': os.getenv('MYSQLPASSWORD', ''),
    'database': os.getenv('MYSQLDATABASE', 'restaurante_db'),
    'port':     int(os.getenv('MYSQLPORT', 3306)),
    'charset':  'utf8mb4',
    'cursorclass': None
}

CATEGORIAS_EGRESOS = [
    'Ingredientes', 'Servicios', 'Sueldos',
    'Mantenimiento', 'Equipos', 'Otros'
]