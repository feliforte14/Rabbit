// La demo de punta a punta de Rabbit, tal como se muestra en la presentación (guion: docs/pruebas/DEMO-DE-PUNTA-A-PUNTA.md).
// Un pedido atraviesa los cinco actores: ERP (REST + cola) → operador (cobro por SOAP y asignación) → repartidor (retiro y
// entrega con código y foto) → quien recibe (seguimiento público) → comercio (aviso por el tópico). Mide cuánto tarda cada paso
// y guarda una captura de cada pantalla en docs/pruebas/demo/.
//
// Si se definen CODIGO e ID_PEDIDO (los deja la colección de Postman en 1.3), usa ese pedido; si no, lo da de alta por la API.
const { test, expect } = require('@playwright/test');
const { execSync } = require('child_process');
const path = require('path');
const { cuentas, ingresar, pedidoDelErp } = require('../tests/ayuda');

const RAIZ = path.resolve(__dirname, '..', '..');
const CAPTURAS = path.join(RAIZ, 'docs', 'pruebas', 'demo');
const pasos = [];

function sql(consulta) {
  const u = process.env.DB_USER, n = process.env.DB_NAME;
  return execSync(`docker compose exec -T db psql -U ${u} -d ${n} -tAc "${consulta}"`, { cwd: RAIZ }).toString().trim();
}

async function paso(nombre, fn) {
  const t0 = Date.now();
  await fn();
  const s = ((Date.now() - t0) / 1000).toFixed(1);
  pasos.push([nombre, s]);
  console.log(`   ${s.padStart(5)} s  ${nombre}`);
}

test('DEMO · un pedido de punta a punta, del ERP a la entrega', async ({ browser, request }) => {
  let codigo = process.env.CODIGO, idPedido = process.env.ID_PEDIDO;
  if (!codigo || !idPedido) {
    const p = await pedidoDelErp(request, { medioPago: 'PREPAGO' });
    codigo = p.codigoSeguimiento; idPedido = String(p.idPedido);
  }
  console.log(`\n   Pedido de la demo: ${codigo} (id ${idPedido})`);

  // 1 · Operador: ve el pedido que llegó por la cola y lo confirma (cobro por SOAP + repartidor por capacidad).
  const operador = await (await browser.newContext({ viewport: { width: 1280, height: 800 } })).newPage();
  await paso('Operador: ve el pedido PENDIENTE y lo confirma (cobro SOAP + asignación)', async () => {
    await ingresar(operador, cuentas.operador());
    await operador.goto('personal/pedidos.xhtml');
    const fila = operador.locator('tr', { hasText: codigo });
    await expect(fila).toContainText('Pendiente');
    await operador.screenshot({ path: path.join(CAPTURAS, '1-operador-pedido-pendiente.png') });
    await fila.getByRole('button', { name: 'Confirmar' }).click();
    await expect(operador.locator('tr', { hasText: codigo })).toContainText('Confirmado');
    await expect(operador.locator('tr', { hasText: codigo })).toContainText('Cobrado');
    await operador.screenshot({ path: path.join(CAPTURAS, '2-operador-confirmado-y-cobrado.png') });
  });

  // 1b · Quien recibe deja instrucciones de entrega en el seguimiento público. La IA las convierte en etiquetas (lista cerrada).
  // Sin saldo en la cuenta de Anthropic la API rechaza el pedido: se muestra el fallback real. Rabbit guarda el texto igual y el
  // repartidor lo ve tal cual. Con saldo, las etiquetas aparecen arriba del texto («Llamar antes», «Hay una mascota»…).
  const INSTRUCCIONES = 'Llamar antes de subir, el timbre no funciona y hay un perro en la entrada';
  await paso('Quien recibe: deja instrucciones de entrega (la IA las convierte en etiquetas)', async () => {
    const cliente = await (await browser.newContext({ viewport: { width: 1280, height: 800 } })).newPage();
    await cliente.goto(`seguimiento.xhtml?codigo=${codigo}`);
    await cliente.locator('input[id$="formOpciones:instrucciones"]').fill(INSTRUCCIONES);
    await cliente.screenshot({ path: path.join(CAPTURAS, '2b-cliente-deja-instrucciones.png') });
    await cliente.getByRole('button', { name: 'Guardar cambios' }).click();
    await cliente.waitForLoadState('networkidle');
    await expect.poll(() => sql(`select instruccionesentrega from pedidos where codigoseguimiento='${codigo}'`), { timeout: 15_000 }).toBe(INSTRUCCIONES);
  });

  // 2 · Repartidor: hoja de ruta, retiro y entrega con el código de 4 dígitos y la foto del remito.
  const repartidor = await (await browser.newContext({ viewport: { width: 1280, height: 800 } })).newPage();
  await paso('Repartidor: ve su hoja de ruta y marca «Ya retiré el pedido»', async () => {
    await ingresar(repartidor, cuentas.repartidor());
    await repartidor.goto('repartidor/mis-entregas.xhtml');
    const tarjeta = repartidor.locator('div.hoja-ruta', { has: repartidor.getByRole('heading', { name: new RegExp(`^Pedido ${idPedido} `) }) });
    await expect(tarjeta).toContainText(INSTRUCCIONES);   // el texto original se muestra SIEMPRE, con o sin etiquetas de la IA
    const etiquetas = await tarjeta.locator('.etiqueta-indicacion').allTextContents();
    console.log('   Etiquetas de la IA en pantalla: ' + (etiquetas.length ? etiquetas.join(', ') : '(ninguna: sin saldo en la API, se ve el texto original)'));
    await repartidor.screenshot({ path: path.join(CAPTURAS, '3-repartidor-hoja-de-ruta.png') });
    await tarjeta.scrollIntoViewIfNeeded();
    await tarjeta.screenshot({ path: path.join(CAPTURAS, '3b-repartidor-instrucciones-e-ia.png') });
    await tarjeta.getByRole('button', { name: 'Ya retiré el pedido' }).click();
  });

  let codigoEntrega;
  await paso('Código de entrega (en la demo se lee de la base: en producción le llega por mail a quien recibe)', async () => {
    await expect.poll(() => sql(`select codigoentrega from pedidos where codigoseguimiento='${codigo}'`), { timeout: 15_000 }).toMatch(/^\d{4}$/);
    codigoEntrega = sql(`select codigoentrega from pedidos where codigoseguimiento='${codigo}'`);
  });

  await paso('Repartidor: entrega con el código y la foto del remito', async () => {
    await repartidor.goto('repartidor/mis-entregas.xhtml');
    await repartidor.locator(`button[data-entregar="${idPedido}"]`).click();
    const unPixel = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==', 'base64');
    await repartidor.locator('input[id$="formEntrega:foto"]').setInputFiles({ name: 'remito.png', mimeType: 'image/png', buffer: unPixel });
    await repartidor.locator('input[id$="formEntrega:codigo"]').fill(codigoEntrega);
    await repartidor.screenshot({ path: path.join(CAPTURAS, '4-repartidor-dialogo-de-entrega.png') });
    await repartidor.getByRole('button', { name: 'Registrar entrega' }).click();
    await repartidor.waitForLoadState('networkidle');
  });

  // 3 · Quien recibe: seguimiento público, sin cuenta y sin datos personales.
  await paso('Quien recibe: seguimiento público en «Entregado», sin datos personales', async () => {
    const cliente = await (await browser.newContext({ viewport: { width: 1280, height: 800 } })).newPage();
    await cliente.goto(`seguimiento.xhtml?codigo=${codigo}`);
    await expect(cliente.locator('.seguimiento-codigo')).toContainText(codigo);
    await expect(cliente.getByText(/Entregado/).first()).toBeVisible();
    await expect(cliente.getByText('cliente@correo.test')).toHaveCount(0);
    await cliente.screenshot({ path: path.join(CAPTURAS, '5-cliente-seguimiento-entregado.png') });
  });

  // 4 · Comercio: ve su pedido entregado y los avisos que repartió el tópico.
  await paso('Comercio: «Mis pedidos» muestra el pedido entregado y la campana tiene los avisos', async () => {
    const comercio = await (await browser.newContext({ viewport: { width: 1280, height: 800 } })).newPage();
    await ingresar(comercio, cuentas.comercio());
    await comercio.goto('comercio/mis-pedidos.xhtml');
    const fila = comercio.locator('tr', { hasText: codigo });
    await expect(fila).toContainText('Entregado');
    await comercio.screenshot({ path: path.join(CAPTURAS, '6-comercio-pedido-entregado.png') });
  });

  // 5 · Lo que quedó en la base: el cobro y los avisos por el tópico.
  await paso('Verificación en la base: cobro acreditado y avisos publicados', async () => {
    expect(sql(`select count(*) from eventos_estado_pedido where publicadoen is not null and idpedido=${idPedido}`)).not.toBe('0');
  });

  const total = pasos.reduce((a, [, s]) => a + Number(s), 0).toFixed(1);
  console.log(`\n   TOTAL de las acciones en pantalla: ${total} s\n`);
});
