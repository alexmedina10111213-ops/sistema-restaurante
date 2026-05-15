from database.connection import get_connection

class UsuariosDAO:
    @staticmethod
    def get_all():
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute("SELECT id, nombre, username, rol, activo, creado_en FROM usuarios ORDER BY id")
            return cur.fetchall()
        conn.close()

    @staticmethod
    def get_by_id(uid):
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM usuarios WHERE id=%s", (uid,))
            return cur.fetchone()
        conn.close()

    @staticmethod
    def get_by_username(username):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM usuarios WHERE username=%s", (username,))
                return cur.fetchone()
        finally:
            conn.close()

    @staticmethod
    def crear(data):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO usuarios (nombre, username, password, rol)
                    VALUES (%s, %s, %s, %s)
                """, (data['nombre'], data['username'], data['password'], data['rol']))
            conn.commit()
        finally:
            conn.close()

    @staticmethod
    def actualizar(uid, data):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE usuarios SET nombre=%s, username=%s, rol=%s, activo=%s
                    WHERE id=%s
                """, (data['nombre'], data['username'], data['rol'], data['activo'], uid))
            conn.commit()
        finally:
            conn.close()

    @staticmethod
    def cambiar_password(uid, hashed):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("UPDATE usuarios SET password=%s WHERE id=%s", (hashed, uid))
            conn.commit()
        finally:
            conn.close()

    @staticmethod
    def eliminar(uid):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM usuarios WHERE id=%s", (uid,))
            conn.commit()
        finally:
            conn.close()