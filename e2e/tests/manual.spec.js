// Prueba del manual de usuario (criterio del Eje A: «el docente elegirá una tarea al azar y la ejecutará siguiendo solo el
// manual; si no puede completarla, se registra un defecto de documentación»).
//
// Cada prueba sigue una tarea del manual (Rabbit_Grupo9_Manual_de_Usuario.pdf) usando SOLO los textos que el manual le
// nombra a la persona: menús, etiquetas y botones, tal como están escritos. No usa ids ni selectores internos. Si el
// manual y la pantalla no coinciden, la prueba falla y eso es un defecto de documentación.
const { test, expect } = require('@playwright/test');
const { cuentas, pedidoDelErp } = require('./ayuda');

const sufijo = () => `${Date.now().toString(36)}${Math.random().toString(36).slice(2, 5)}`;

async function iniciarSesion(page, { usuario, clave }) {
  // Manual 2.1: «En Iniciar sesión, escribí tu usuario y tu contraseña y tocá Ingresar».
  await page.goto('login.xhtml');
  await expect(page.getByText('Iniciar sesión').first()).toBeVisible();
  await page.getByLabel('Usuario').fill(usuario);
  await page.getByLabel('Contraseña').fill(clave);
  await page.getByRole('button', { name: 'Ingresar' }).click();
}

test('MAN-1 · 2.1 Ingresar a Rabbit: el comercio llega a Mis pedidos', async ({ page, request }) => {
  // «La conexión es siempre segura (HTTPS): si entrás por http://, la página te redirige sola».
  const http = await request.get('http://localhost:8080/Rabbit/login.xhtml', { maxRedirects: 0, failOnStatusCode: false });
  expect([301, 302, 303, 307, 308]).toContain(http.status());
  expect(http.headers()['location']).toMatch(/^https:/);

  await iniciarSesion(page, cuentas.comercio());
  // «el comercio a Mis pedidos»
  await expect(page).toHaveURL(/comercio\/mis-pedidos\.xhtml/);
  await expect(page.getByRole('heading', { name: /Mis pedidos/ })).toBeVisible();
});

test('MAN-2 · 4.1 Seguir el pedido: Seguí tu pedido, código y Buscar', async ({ page, request }) => {
  const pedido = await pedidoDelErp(request);
  // «entrá a Rabbit y tocá Seguí tu pedido. Escribí el código y tocá Buscar».
  await page.goto('login.xhtml');
  await page.getByRole('link', { name: /Seguí tu pedido/ }).click();
  await page.getByRole('textbox').first().fill(pedido.codigoSeguimiento);
  await page.getByRole('button', { name: 'Buscar' }).click();
  // «Vas a ver el estado con una línea de tiempo y el día en que llega.»
  await expect(page.getByText(pedido.codigoSeguimiento).first()).toBeVisible();
  await expect(page.getByText(/Pendiente|Confirmado|Estado/).first()).toBeVisible();
  // «Si el código no existe, la página dice "No encontramos ese código"».
  await page.getByRole('textbox').first().fill('RB-NOEXISTE');
  await page.getByRole('button', { name: 'Buscar' }).click();
  await expect(page.getByText('No encontramos ese código')).toBeVisible();
  // «Por privacidad, el seguimiento no muestra tu nombre, tu teléfono ni tu dirección.»
  await expect(page.getByText('e2e@demo.test')).toHaveCount(0);
});

test('MAN-3 · 5.3 Anunciar mercadería: Depósito de destino, producto, Anunciar mercadería', async ({ page }) => {
  await iniciarSesion(page, cuentas.comercio());
  await page.getByRole('link', { name: 'Mi stock' }).click();
  // «En Avisar mercadería que vas a mandar, elegí el Depósito de destino.»
  await expect(page.getByText('Avisar mercadería que vas a mandar')).toBeVisible();
  await page.getByLabel('Depósito de destino').selectOption({ index: 1 });
  // «Cargá cada producto con su cantidad y el peso de una unidad.»
  const producto = `[TEST] Manual ${sufijo()}`;
  await page.getByPlaceholder('Nombre del producto').first().fill(producto);
  await page.getByPlaceholder('Cantidad').first().fill('5');
  await page.getByPlaceholder('Kg por unidad').first().fill('0.5');
  // «Para sumar renglones, Agregar otro producto.»
  await expect(page.getByRole('button', { name: 'Agregar otro producto' })).toBeVisible();
  // «Si querés, escribí Aclaraciones para el depósito y tocá Anunciar mercadería.»
  await page.getByLabel('Aclaraciones para el depósito').fill('Prueba del manual');
  await page.getByRole('button', { name: 'Anunciar mercadería' }).click();
  // «La orden aparece en Mis órdenes de recepción como Anunciada.»
  await expect(page.getByText('Mis órdenes de recepción')).toBeVisible();
  const orden = page.locator('tr', { hasText: 'Anunciada' }).filter({ hasText: producto }).or(page.locator('tr', { hasText: 'Anunciada' })).first();
  await expect(orden).toBeVisible();
  // «Mientras esté anunciada podés cancelarla.»
  await expect(orden.getByRole('button', { name: 'Cancelar' })).toBeVisible();
  await orden.getByRole('button', { name: 'Cancelar' }).click();
});

test('MAN-4 · 5.4 Mis puntos de picking: Agregar punto de picking, Dar de baja y Reactivar', async ({ page }) => {
  await iniciarSesion(page, cuentas.comercio());
  await page.getByRole('link', { name: 'Mis puntos de picking' }).click();
  const nombre = `[TEST] Manual ${sufijo()}`;
  // «completá Nombre y Dirección y tocá Agregar punto de picking»
  await page.getByLabel('Nombre').fill(nombre);
  await page.getByLabel('Dirección').fill('Thames 1500, CABA');
  await page.getByRole('button', { name: 'Agregar punto de picking' }).click();
  const fila = page.locator('tr', { hasText: nombre });
  await expect(fila).toBeVisible();
  // «Un punto se puede Dar de baja y Reactivar»
  await fila.getByRole('button', { name: 'Dar de baja' }).click();
  await page.locator('tr', { hasText: nombre }).getByRole('button', { name: 'Reactivar' }).click();
  await expect(page.locator('tr', { hasText: nombre }).getByRole('button', { name: 'Dar de baja' })).toBeVisible();
});

test('MAN-5 · 7.7 Comercios: Registrar nuevo comercio, Dar de baja y Reactivar', async ({ page }) => {
  await iniciarSesion(page, cuentas.admin());
  await page.getByRole('link', { name: 'Comercios' }).first().click();
  // «Registrar nuevo comercio: nombre, razón social, CUIT (formato XX-XXXXXXXX-X), email y teléfono.»
  const id = sufijo();
  const nombre = `[TEST] Manual ${id}`;
  const cuit = `30-${String(Math.floor(10000000 + Math.random() * 89999999))}-${Math.floor(Math.random() * 9)}`;
  await expect(page.getByText('Registrar nuevo comercio')).toBeVisible();
  await page.getByLabel('Nombre', { exact: false }).first().fill(nombre);
  await page.getByLabel('Razón social').fill(`${nombre} SA`);
  await page.getByLabel('CUIT').fill(cuit);
  await page.getByLabel('Email', { exact: false }).first().fill(`manual-${id}@demo.test`);
  await page.getByLabel('Teléfono', { exact: false }).first().fill('11 5555-0000');
  await page.getByRole('button', { name: 'Registrar' }).click();
  const fila = page.locator('tr', { hasText: nombre });
  await expect(fila).toBeVisible();
  // «Cada comercio se puede Dar de baja y Reactivar.»
  await fila.getByRole('button', { name: 'Dar de baja' }).click();
  await page.locator('tr', { hasText: nombre }).getByRole('button', { name: 'Reactivar' }).click();
  await expect(page.locator('tr', { hasText: nombre }).getByRole('button', { name: 'Dar de baja' })).toBeVisible();
});

test('MAN-6 · 7.8 Depósitos y stock: Registrar nuevo depósito, Ver stock y Cargar stock', async ({ page }) => {
  await iniciarSesion(page, cuentas.admin());
  await page.getByRole('link', { name: 'Depósitos y stock' }).click();
  const id = sufijo();
  const nombre = `[TEST] Manual ${id}`;
  // «Registrar nuevo depósito: nombre, dirección, provincia, localidad y código postal.»
  await expect(page.getByText('Registrar nuevo depósito')).toBeVisible();
  await page.getByLabel('Nombre').fill(nombre);
  await page.getByLabel('Dirección').fill('Av. Rivadavia 4500');
  await page.getByLabel('Provincia').fill('Buenos Aires');
  await page.getByLabel('Localidad').fill('CABA');
  await page.getByLabel('Código Postal').fill('1424');
  await page.getByRole('button', { name: 'Registrar' }).click();
  // «En la fila del depósito, Ver stock. En Cargar stock, elegí el comercio dueño, el producto, la cantidad, el peso por
  //  unidad (obligatorio) y las medidas de una unidad en cm (alto, ancho y largo)».
  const fila = page.locator('tr', { hasText: nombre });
  await expect(fila).toBeVisible();
  await fila.getByText('Ver stock').first().click();
  await page.getByLabel('Comercio').selectOption({ label: 'Almacén Demo 1' });
  const producto = `[TEST] Producto ${id}`;
  await page.getByLabel('Producto').fill(producto);
  await page.getByLabel('Cantidad').fill('8');
  await page.getByLabel(/Peso/).fill('1.2');
  await page.getByLabel('Alto').fill('10');
  await page.getByLabel('Ancho').fill('10');
  await page.getByLabel('Largo').fill('10');
  await page.getByRole('button', { name: 'Cargar stock' }).click();
  await expect(page.locator('tr', { hasText: producto })).toBeVisible();
});
