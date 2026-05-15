from database.connection import get_connection

class EgresosDAO:
    @staticmethod
    def get_all(fecha_inicio=None, fecha_fin=None):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                q = """
                    SELECT e.*, u.nombre as registrado_por
                    FROM egresos e
                    LEFT JOIN usuarios u ON e.usuario_id = u.id
                """
                params = []
                if fecha_inicio and fecha_fin:
                    q += " WHERE DATE(e.fecha) BETWEEN %s AND %s"
                    params = [fecha_inicio, fecha_fin]
                q += " ORDER BY e.fecha DESC"
                cur.execute(q, params)
                return cur.fetchall()
        finally:
            conn.close()

    @staticmethod
    def crear(data):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO egresos (descripcion, monto, categoria, usuario_id)
                    VALUES (%s, %s, %s, %s)
                """, (data['descripcion'], data['monto'], data['categoria'], data['usuario_id']))
            conn.commit()
        finally:
            conn.close()

    @staticmethod
    def actualizar(eid, data):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE egresos SET descripcion=%s, monto=%s, categoria=%s
                    WHERE id=%s
                """, (data['descripcion'], data['monto'], data['categoria'], eid))
            conn.commit()
        finally:
            conn.close()

    @staticmethod
    def eliminar(eid):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM egresos WHERE id=%s", (eid,))
            conn.commit()
        finally:
            conn.close()

    @staticmethod
    def resumen_por_categoria():
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT categoria, SUM(monto) as total
                    FROM egresos
                    WHERE fecha >= DATE_SUB(NOW(), INTERVAL 30 DAY)
                    GROUP BY categoria
                    ORDER BY total DESC
                """)
                return cur.fetchall()
        finally:
            conn.close()

    @staticmethod
    def totales_hoy():
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT COALESCE(SUM(monto),0) as total, COUNT(*) as cantidad
                    FROM egresos WHERE DATE(fecha) = CURDATE()
                """)
                return cur.fetchone()
        finally:
            conn.close()

    @staticmethod
    def resumen_por_categoria(anio=None, mes=None):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                params = []
                where = "WHERE 1=1"
                if anio:
                    where += " AND YEAR(fecha) = %s"
                    params.append(anio)
                if mes:
                    where += " AND MONTH(fecha) = %s"
                    params.append(mes)
                cur.execute(f"""
                    SELECT categoria, SUM(monto) as total
                    FROM egresos
                    {where}
                    GROUP BY categoria
                    ORDER BY total DESC
                """, params)
                return cur.fetchall()
        finally:
            conn.close()