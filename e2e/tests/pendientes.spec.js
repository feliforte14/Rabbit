// Lo que figuraba como «sin ejecutar» en el informe de ejecución (FLUJO-DE-PRUEBAS 2.2, 2.3, 3 y 10.2) y la
// inyección en los formularios JSF (criterio SEC 5, que estaba NO VERIFICABLE). Todo por la pantalla, como lo
// haría una persona. Los datos llevan «[TEST]» para que scripts/Rabbit-limpieza-datos-de-prueba.sql los borre.
const { test, expect } = require('@playwright/test');
const { cuentas, ingresar } = require('./ayuda');

const sufijo = () => `${Date.now().toString(36)}${Math.random().toString(36).slice(2, 5)}`;

test('E2E-12 · Alta de un depósito y de su stock por pantalla (2.2)', async ({ page }) => {
  const id = sufijo();
  const nombre = `[TEST] Depósito ${id}`;
  await ingresar(page, cuentas.admin());
  await page.goto('personal/depositos.xhtml');

  await page.locator('#formAlta\\:nombre').fill(nombre);
  await page.locator('#formAlta\\:direccion').fill('Av. Rivadavia 4500');
  await page.locator('#formAlta\\:provincia').fill('Buenos Aires');
  await page.locator('#formAlta\\:localidad').fill('CABA');
  await page.locator('#formAlta\\:codigoPostal').fill('1424');
  await page.locator('#formAlta').getByRole('button', { name: 'Registrar' }).click();

  const fila = page.locator('tr', { hasText: nombre });
  await expect(fila).toBeVisible();

  // Desde la fila del depósito se llega a su stock y se carga un producto con su peso.
  await fila.getByRole('link', { name: /Ver stock/ }).or(fila.getByRole('button', { name: /Ver stock/ })).first().click();
  await expect(page).toHaveURL(/items\.xhtml/);
  const producto = `[TEST] Mate ${id}`;
  await page.locator('#formAlta\\:comercio').selectOption({ label: 'Almacén Demo 1' });
  await page.locator('#formAlta\\:producto').fill(producto);
  await page.locator('#formAlta\\:cantidad').fill('12');
  await page.locator('#formAlta\\:peso').fill('0.9');
  await page.locator('#formAlta\\:alto').fill('10');
  await page.locator('#formAlta\\:ancho').fill('10');
  await page.locator('#formAlta\\:largo').fill('10');
  await page.getByRole('button', { name: 'Cargar stock' }).click();

  const item = page.locator('tr', { hasText: producto });
  await expect(item).toBeVisible();
  await expect(item).toContainText('12');
  await expect(item).toContainText(/0,9 kg/); // 10.1: el peso se ve en la tabla
});

test('E2E-13 · Alta de un repartidor y cambio de su capacidad (2.3 y 10.2)', async ({ page }) => {
  const id = sufijo();
  const nombre = `[TEST] Repartidor ${id}`;
  await ingresar(page, cuentas.admin());
  await page.goto('personal/repartidores.xhtml');

  await page.locator('#formAlta\\:nombre').fill(nombre);
  await page.locator('#formAlta\\:telefono').fill('11 5555-1234');
  await page.locator('#formAlta\\:capacidadKg').fill('60');
  await page.locator('#formAlta\\:capacidadBultos').fill('20');
  await page.locator('#formAlta').getByRole('button', { name: 'Registrar' }).click();
  const fila = page.locator('tr', { hasText: nombre });
  await expect(fila).toBeVisible();
  await expect(fila).toContainText('60');

  // La capacidad se cambia después desde su propio formulario.
  await page.locator('#formCapacidad\\:repartidorCapacidad').selectOption({ label: `${nombre} (60 kg · 20 bultos)` });
  await page.locator('#formCapacidad\\:capacidadKgNueva').fill('45');
  await page.locator('#formCapacidad\\:capacidadBultosNueva').fill('12');
  await page.getByRole('button', { name: 'Guardar capacidad' }).click();
  await expect(page.locator('tr', { hasText: nombre })).toContainText('45');
});

test('E2E-14 · El comercio agrega un punto de picking y ve su stock sin poder editarlo (3)', async ({ page }) => {
  const id = sufijo();
  const nombre = `[TEST] Punto ${id}`;
  await ingresar(page, cuentas.comercio());
  await page.goto('comercio/puntos-picking.xhtml');
  await expect(page.getByRole('heading', { name: /Mis puntos de picking/ })).toBeVisible();

  await page.locator('#formAlta\\:nombre').fill(nombre);
  await page.locator('#formAlta\\:direccion').fill('Thames 1500, CABA');
  await page.getByRole('button', { name: 'Agregar punto de picking' }).click();
  await expect(page.locator('tr', { hasText: nombre })).toBeVisible();

  // El stock del comercio es de solo lectura: lo carga el personal de Rabbit.
  await page.goto('comercio/mi-stock.xhtml');
  await expect(page.getByText('Yerba mate 1 kg').first()).toBeVisible();
  await expect(page.getByRole('button', { name: 'Editar' })).toHaveCount(0);
  await expect(page.getByRole('button', { name: 'Eliminar' })).toHaveCount(0);
});

// ---- Criterio SEC 5: inyección SQL / XSS / texto enorme en los formularios JSF ----
const CARGAS = [
  { nombre: 'xss de imagen', texto: '<img src=x onerror=window.__xss=1>' },
  { nombre: 'xss de script', texto: '<script>window.__xss=1</script>' },
  { nombre: 'sql', texto: "'; DROP TABLE comercios; --" },
  { nombre: 'sql con OR', texto: "' OR '1'='1" },
  { nombre: 'expresión EL', texto: '#{1+1} ${7*7}' },
  { nombre: 'texto enorme', texto: 'A'.repeat(6000) },
];

async function sinDanos(page, carga) {
  const dialogos = [];
  page.on('dialog', (d) => { dialogos.push(d.message()); d.dismiss(); });
  // No se ejecutó nada, la página no cayó y no se muestra un error del servidor.
  expect(await page.evaluate(() => window.__xss), `${carga.nombre}: se ejecutó un script`).toBeUndefined();
  expect(dialogos, `${carga.nombre}: apareció un diálogo`).toEqual([]);
  await expect(page.getByText(/Algo salió mal|Internal Server Error|Exception|at com\.rabbit/i)).toHaveCount(0);
  // El texto no se interpreta como HTML: no hay un <img src=x> ni un <script> creado desde la entrada.
  await expect(page.locator('img[src="x"]')).toHaveCount(0);
}

for (const carga of CARGAS) {
  test(`SEG-7 · Depósito: ${carga.nombre} no se ejecuta ni rompe la pantalla`, async ({ page }) => {
    await ingresar(page, cuentas.admin());
    await page.goto('personal/depositos.xhtml');
    await page.locator('#formAlta\\:nombre').fill(carga.texto);
    await page.locator('#formAlta\\:direccion').fill(carga.texto);
    await page.locator('#formAlta\\:provincia').fill('Buenos Aires');
    await page.locator('#formAlta\\:localidad').fill('CABA');
    await page.locator('#formAlta\\:codigoPostal').fill('1424');
    await page.locator('#formAlta').getByRole('button', { name: 'Registrar' }).click();
    await page.waitForLoadState('networkidle');
    await sinDanos(page, carga);
    if (carga.texto.length > 255) {
      // un texto enorme se rechaza con un mensaje claro y no se guarda
      await expect(page.getByText(/Como máximo 255 caracteres|no permitid|inválid/i).first()).toBeVisible();
    }
  });
}

test('SEG-8 · Punto de picking del comercio: HTML en el nombre se guarda como texto', async ({ page }) => {
  const carga = CARGAS[0];
  await ingresar(page, cuentas.comercio());
  await page.goto('comercio/puntos-picking.xhtml');
  await page.locator('#formAlta\\:nombre').fill(`[TEST] ${carga.texto}`);
  await page.locator('#formAlta\\:direccion').fill('Thames 1500, CABA');
  await page.getByRole('button', { name: 'Agregar punto de picking' }).click();
  await page.waitForLoadState('networkidle');
  await sinDanos(page, carga);
  // Si se guardó, se ve como texto literal.
  const fila = page.locator('tr', { hasText: '[TEST] <img' });
  if (await fila.count()) await expect(fila.first()).toContainText('<img src=x');
});

test('SEG-9 · Login: usuario con inyección SQL no entra y no muestra detalles internos', async ({ page }) => {
  await page.goto('login.xhtml');
  await page.locator('#formLogin\\:username').fill("admin' OR '1'='1");
  await page.locator('#formLogin\\:password').fill("' OR '1'='1");
  await page.getByRole('button', { name: 'Ingresar' }).click();
  await expect(page).toHaveURL(/login\.xhtml/);
  await expect(page.getByText('Usuario o contraseña incorrectos')).toBeVisible();
  await sinDanos(page, { nombre: 'login con SQL' });
});
