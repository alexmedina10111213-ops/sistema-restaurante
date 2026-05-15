let carrito = {};
let tipoPagoSeleccionado = 'efectivo';

// ── Tipo de pago ──────────────────────────────────────────────────────────
function seleccionarPago(tipo) {
  tipoPagoSeleccionado = tipo;
  const colores = {
    efectivo: 'border-green-500 bg-green-50 text-green-700',
    tarjeta:  'border-blue-500 bg-blue-50 text-blue-700',
    yape:     'border-purple-500 bg-purple-50 text-purple-700',
    plin:     'border-teal-500 bg-teal-50 text-teal-700',
  };
  document.querySelectorAll('.pago-btn').forEach(btn => {
    const pago = btn.dataset.pago;
    btn.className = `pago-btn py-2 rounded-lg text-xs font-semibold border-2 transition ${
      pago === tipo
        ? colores[pago]
        : 'border-gray-200 text-gray-600 hover:border-gray-400'
    }`;
  });
}

// ── Filtro de categorías ──────────────────────────────────────────────────
let categoriaActiva = '';

function filtrarCategoria(cat) {
  categoriaActiva = cat;
  document.querySelectorAll('.cat-btn').forEach(btn => {
    const activo = btn.dataset.cat === cat;
    btn.className = `cat-btn px-3 py-1 rounded-full text-xs font-medium border transition ${
      activo
        ? 'border-yellow-400 bg-yellow-400 text-gray-900'
        : 'border-gray-300 text-gray-600 hover:border-yellow-400'
    }`;
  });
  aplicarFiltros();
}

function aplicarFiltros() {
  const q = document.getElementById('buscarProducto').value.toLowerCase();
  document.querySelectorAll('#listaProductos .prod-btn').forEach(btn => {
    const nombre = btn.querySelector('p').textContent.toLowerCase();
    const cat    = btn.dataset.cat;
    const matchQ   = nombre.includes(q);
    const matchCat = !categoriaActiva || cat === categoriaActiva;
    btn.style.display = matchQ && matchCat ? '' : 'none';
  });
}

// ── Carrito ───────────────────────────────────────────────────────────────
function agregarProducto(id, nombre, precio) {
  if (carrito[id]) {
    carrito[id].cantidad += 1;
  } else {
    carrito[id] = { id, nombre, precio: parseFloat(precio), cantidad: 1 };
  }
  renderCarrito();
}

function cambiarCantidad(id, delta) {
  if (!carrito[id]) return;
  carrito[id].cantidad += delta;
  if (carrito[id].cantidad <= 0) delete carrito[id];
  renderCarrito();
}

function renderCarrito() {
  const div   = document.getElementById('carrito');
  const items = Object.values(carrito);

  if (items.length === 0) {
    div.innerHTML = '<p class="text-gray-400 text-sm text-center py-8">Agrega productos para comenzar</p>';
    document.getElementById('totalVenta').textContent = 'S/ 0.00';
    return;
  }

  let html  = '';
  let total = 0;
  items.forEach(item => {
    const sub = item.precio * item.cantidad;
    total += sub;
    html += `
      <div class="flex items-center justify-between bg-gray-50 rounded-lg px-3 py-2">
        <div class="flex-1 min-w-0 mr-2">
          <p class="text-sm font-medium text-gray-700 truncate">${item.nombre}</p>
          <p class="text-xs text-gray-400">S/ ${item.precio.toFixed(2)} c/u</p>
        </div>
        <div class="flex items-center gap-1 shrink-0">
          <button onclick="cambiarCantidad(${item.id}, -1)"
                  class="w-6 h-6 rounded-full bg-gray-200 hover:bg-red-100 text-sm font-bold flex items-center justify-center">−</button>
          <span class="w-6 text-center text-sm font-bold">${item.cantidad}</span>
          <button onclick="cambiarCantidad(${item.id}, 1)"
                  class="w-6 h-6 rounded-full bg-gray-200 hover:bg-green-100 text-sm font-bold flex items-center justify-center">+</button>
          <span class="ml-1 text-sm font-semibold text-green-600 w-16 text-right">S/ ${sub.toFixed(2)}</span>
        </div>
      </div>`;
  });

  div.innerHTML = html;
  document.getElementById('totalVenta').textContent = `S/ ${total.toFixed(2)}`;
}

function limpiarCarrito() {
  carrito = {};
  renderCarrito();
}

// ── Registrar venta ───────────────────────────────────────────────────────
function registrarVenta() {
  const mesa  = document.getElementById('mesa').value;
  const items = Object.values(carrito).map(i => ({
    producto_id:    i.id,
    cantidad:       i.cantidad,
    precio_unitario: i.precio,
    subtotal: +(i.precio * i.cantidad).toFixed(2)
  }));

  if (!items.length) { alert('Agrega productos al carrito.'); return; }
  if (!mesa || mesa < 1) { alert('Ingresa un número de mesa válido.'); return; }

  const form = document.createElement('form');
  form.method = 'POST';
  form.action = '/ventas/registrar';

  const add = (name, value) => {
    const inp = document.createElement('input');
    inp.name = name; inp.value = value;
    form.appendChild(inp);
  };

  add('mesa', mesa);
  add('items', JSON.stringify(items));
  add('tipo_pago', tipoPagoSeleccionado);

  document.body.appendChild(form);
  form.submit();
}

// ── Búsqueda de productos ─────────────────────────────────────────────────
document.getElementById('buscarProducto').addEventListener('input', aplicarFiltros);