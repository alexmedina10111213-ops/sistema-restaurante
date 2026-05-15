def validar_usuario(data):
    errores = []
    if not data.get('nombre', '').strip():
        errores.append('El nombre es obligatorio.')
    if not data.get('username', '').strip():
        errores.append('El username es obligatorio.')
    if len(data.get('username', '')) < 3:
        errores.append('El username debe tener al menos 3 caracteres.')
    return errores

def validar_producto(data):
    errores = []
    if not data.get('nombre', '').strip():
        errores.append('El nombre del producto es obligatorio.')
    try:
        precio = float(data.get('precio', 0))
        if precio <= 0:
            errores.append('El precio debe ser mayor a 0.')
    except (ValueError, TypeError):
        errores.append('El precio debe ser un número válido.')
    return errores

def validar_egreso(data):
    errores = []
    if not data.get('descripcion', '').strip():
        errores.append('La descripción es obligatoria.')
    try:
        monto = float(data.get('monto', 0))
        if monto <= 0:
            errores.append('El monto debe ser mayor a 0.')
    except (ValueError, TypeError):
        errores.append('El monto debe ser un número válido.')
    return errores