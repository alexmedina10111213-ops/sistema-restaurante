from database.connection import get_connection

class ProductosDAO:
    @staticmethod
    def get_all(solo_activos=False):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                q = "SELECT * FROM productos"
                if solo_activos:
                    q += " WHERE activo=1"
                q += " ORDER BY categoria, nombre"
                cur.execute(q)
                return cur.fetchall()
        finally:
            conn.close()

    @staticmethod
    def get_by_id(pid):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM productos WHERE id=%s", (pid,))
                return cur.fetchone()
        finally:
            conn.close()

    @staticmethod
    def crear(data):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO productos (nombre, descripcion, precio, categoria)
                    VALUES (%s, %s, %s, %s)
                """, (data['nombre'], data['descripcion'], data['precio'], data['categoria']))
            conn.commit()
        finally:
            conn.close()

    @staticmethod
    def actualizar(pid, data):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE productos SET nombre=%s, descripcion=%s, precio=%s,
                    categoria=%s, activo=%s WHERE id=%s
                """, (data['nombre'], data['descripcion'], data['precio'],
                      data['categoria'], data['activo'], pid))
            conn.commit()
        finally:
            conn.close()

    @staticmethod
    def eliminar(pid):
        """
        Intenta eliminar el producto. Si tiene ventas asociadas (FK constraint),
        lo desactiva en lugar de eliminarlo para preservar el historial.
        Retorna True si fue eliminado, False si fue desactivado.
        """
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                # Verificar si tiene registros en detalle_ventas
                cur.execute(
                    "SELECT COUNT(*) as cnt FROM detalle_ventas WHERE producto_id=%s", (pid,)
                )
                tiene_ventas = cur.fetchone()['cnt'] > 0

                if tiene_ventas:
                    # No se puede eliminar: desactivar para mantener historial
                    cur.execute("UPDATE productos SET activo=0 WHERE id=%s", (pid,))
                    conn.commit()
                    return False  # desactivado
                else:
                    cur.execute("DELETE FROM productos WHERE id=%s", (pid,))
                    conn.commit()
                    return True   # eliminado
        finally:
            conn.close()