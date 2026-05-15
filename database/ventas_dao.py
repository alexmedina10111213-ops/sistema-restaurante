from database.connection import get_connection

class VentasDAO:

    @staticmethod
    def registrar_venta(mesa, total, usuario_id, items, tipo_pago='efectivo'):
        """items = [{'producto_id': x, 'cantidad': y, 'precio_unitario': z, 'subtotal': w}]"""
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO ventas (numero_mesa, total, tipo_pago, usuario_id)
                    VALUES (%s, %s, %s, %s)
                """, (mesa, total, tipo_pago, usuario_id))
                venta_id = cur.lastrowid
                for item in items:
                    cur.execute("""
                        INSERT INTO detalle_ventas
                        (venta_id, producto_id, cantidad, precio_unitario, subtotal)
                        VALUES (%s, %s, %s, %s, %s)
                    """, (venta_id, item['producto_id'], item['cantidad'],
                          item['precio_unitario'], item['subtotal']))
            conn.commit()
            return venta_id
        finally:
            conn.close()

    @staticmethod
    def get_ventas(fecha_inicio=None, fecha_fin=None, limit=50):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                q = """
                    SELECT v.*, u.nombre as cajero
                    FROM ventas v
                    LEFT JOIN usuarios u ON v.usuario_id = u.id
                """
                params = []
                if fecha_inicio and fecha_fin:
                    q += " WHERE DATE(v.fecha) BETWEEN %s AND %s"
                    params = [fecha_inicio, fecha_fin]
                q += " ORDER BY v.fecha DESC LIMIT %s"
                params.append(limit)
                cur.execute(q, params)
                return cur.fetchall()
        finally:
            conn.close()

    @staticmethod
    def get_detalle(venta_id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT dv.*, p.nombre as producto
                    FROM detalle_ventas dv
                    JOIN productos p ON dv.producto_id = p.id
                    WHERE dv.venta_id = %s
                """, (venta_id,))
                return cur.fetchall()
        finally:
            conn.close()

    @staticmethod
    def resumen_diario():
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT DATE(fecha) as dia,
                           SUM(total) as total_ventas,
                           COUNT(*) as num_ventas
                    FROM ventas
                    WHERE fecha >= DATE_SUB(NOW(), INTERVAL 30 DAY)
                    GROUP BY DATE(fecha)
                    ORDER BY dia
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
                    SELECT COALESCE(SUM(total),0) as total,
                           COUNT(*) as cantidad
                    FROM ventas WHERE DATE(fecha) = CURDATE()
                """)
                return cur.fetchone()
        finally:
            conn.close()

    @staticmethod
    def top_productos(limit=5):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT p.nombre, SUM(dv.cantidad) as total_vendido,
                           SUM(dv.subtotal) as ingresos
                    FROM detalle_ventas dv
                    JOIN productos p ON dv.producto_id = p.id
                    JOIN ventas v ON dv.venta_id = v.id
                    WHERE v.fecha >= DATE_SUB(NOW(), INTERVAL 30 DAY)
                    GROUP BY p.id, p.nombre
                    ORDER BY total_vendido DESC LIMIT %s
                """, (limit,))
                return cur.fetchall()
        finally:
            conn.close()

    # ── Dashboard dinámico ──────────────────────────────────────────────────

    @staticmethod
    def ventas_mensuales(anio):
        """Ventas agrupadas por mes para un año dado."""
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT MONTH(fecha) as mes,
                           SUM(total) as total_ventas,
                           COUNT(*) as num_ventas
                    FROM ventas
                    WHERE YEAR(fecha) = %s
                    GROUP BY MONTH(fecha)
                    ORDER BY mes
                """, (anio,))
                return cur.fetchall()
        finally:
            conn.close()

    @staticmethod
    def ventas_diarias(anio, mes):
        """Ventas agrupadas por día para un año/mes dado."""
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT DAY(fecha) as dia,
                           SUM(total) as total_ventas,
                           COUNT(*) as num_ventas
                    FROM ventas
                    WHERE YEAR(fecha) = %s AND MONTH(fecha) = %s
                    GROUP BY DAY(fecha)
                    ORDER BY dia
                """, (anio, mes))
                return cur.fetchall()
        finally:
            conn.close()

    @staticmethod
    def ventas_semanales(anio, mes):
        """Ventas agrupadas por semana del mes."""
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT WEEK(fecha, 1) as semana,
                           MIN(DATE(fecha)) as inicio_semana,
                           SUM(total) as total_ventas,
                           COUNT(*) as num_ventas
                    FROM ventas
                    WHERE YEAR(fecha) = %s AND MONTH(fecha) = %s
                    GROUP BY WEEK(fecha, 1)
                    ORDER BY semana
                """, (anio, mes))
                return cur.fetchall()
        finally:
            conn.close()

    @staticmethod
    def ventas_por_tipo_pago(anio, mes=None):
        """Distribución de ventas por tipo de pago."""
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                params = [anio]
                where = "WHERE YEAR(fecha) = %s"
                if mes:
                    where += " AND MONTH(fecha) = %s"
                    params.append(mes)
                cur.execute(f"""
                    SELECT tipo_pago,
                           COUNT(*) as num_ventas,
                           SUM(total) as total_ventas
                    FROM ventas
                    {where}
                    GROUP BY tipo_pago
                """, params)
                return cur.fetchall()
        finally:
            conn.close()

    @staticmethod
    def ventas_por_categoria(anio, mes=None):
        """Ventas agrupadas por categoría de producto."""
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                params = [anio]
                where = "WHERE YEAR(v.fecha) = %s"
                if mes:
                    where += " AND MONTH(v.fecha) = %s"
                    params.append(mes)
                cur.execute(f"""
                    SELECT p.categoria,
                           SUM(dv.subtotal) as total_ventas,
                           SUM(dv.cantidad) as total_unidades
                    FROM detalle_ventas dv
                    JOIN productos p ON dv.producto_id = p.id
                    JOIN ventas v ON dv.venta_id = v.id
                    {where}
                    GROUP BY p.categoria
                    ORDER BY total_ventas DESC
                """, params)
                return cur.fetchall()
        finally:
            conn.close()

    @staticmethod
    def ventas_por_usuario(anio, mes=None):
        """Ventas agrupadas por usuario/cajero."""
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                params = [anio]
                where = "WHERE YEAR(v.fecha) = %s"
                if mes:
                    where += " AND MONTH(v.fecha) = %s"
                    params.append(mes)
                cur.execute(f"""
                    SELECT u.nombre as cajero,
                           COUNT(v.id) as num_ventas,
                           SUM(v.total) as total_ventas
                    FROM ventas v
                    JOIN usuarios u ON v.usuario_id = u.id
                    {where}
                    GROUP BY u.id, u.nombre
                    ORDER BY total_ventas DESC
                """, params)
                return cur.fetchall()
        finally:
            conn.close()

    @staticmethod
    def totales_periodo(anio, mes=None):
        """Totales de ventas para el período seleccionado."""
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                params = [anio]
                where = "WHERE YEAR(fecha) = %s"
                if mes:
                    where += " AND MONTH(fecha) = %s"
                    params.append(mes)
                cur.execute(f"""
                    SELECT COALESCE(SUM(total), 0) as total_ventas,
                           COUNT(*) as num_ventas,
                           COALESCE(AVG(total), 0) as ticket_promedio,
                           COALESCE(MAX(total), 0) as venta_maxima
                    FROM ventas {where}
                """, params)
                return cur.fetchone()
        finally:
            conn.close()

    @staticmethod
    def anios_disponibles():
        """Lista de años con ventas registradas."""
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT DISTINCT YEAR(fecha) as anio
                    FROM ventas
                    ORDER BY anio DESC
                """)
                return [r['anio'] for r in cur.fetchall()]
        finally:
            conn.close()


    @staticmethod
    def get_by_id(venta_id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM ventas WHERE id=%s", (venta_id,))
                return cur.fetchone()
        finally:
            conn.close()

    @staticmethod
    def eliminar(venta_id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM detalle_ventas WHERE venta_id=%s", (venta_id,))
                cur.execute("DELETE FROM ventas WHERE id=%s", (venta_id,))
            conn.commit()
        finally:
            conn.close()