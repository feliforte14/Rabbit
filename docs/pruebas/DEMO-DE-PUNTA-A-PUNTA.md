# Demo de punta a punta · guion para la presentación final

Presentación de 15 a 20 minutos: **comercial (5 min) → criterios de testing y seguridad (5 min) → demo (7 min) → cierre (2 min)**. Este guion es la
parte de la demo. Todo lo que figura acá se ensayó contra el compose limpio (`docker compose up`); el recorrido por pantalla tarda unos 6 segundos
de acciones, el resto es hablar.

## 0. Antes de entrar (10 minutos antes)

```bash
cd ~/Developer/Rabbit
docker compose down -v && docker compose up -d      # base limpia: la semilla trae cuentas demo.* e ítem 101
sh scripts/demo/stock-realista.sh                    # stock creíble (60 / 24 / 45) y sin el «Producto de carga» del k6
docker compose ps                                    # rabbit-db-1 y rabbit-wildfly-1 en "healthy"
```

- Contraseña de todas las cuentas `demo.*`: `DEMO_PASSWORD` del `.env` (no se muestra en pantalla ni en las diapositivas).
- Postman: importar **una sola colección**, `docs/pruebas/Rabbit-Demo.postman_collection.json` (corta: flujo feliz y casos que fallan a propósito; trae URLs y usuarios; las tres
  claves hay que completarlas con `DEMO_PASSWORD` si no vienen cargadas); apagar «SSL certificate verification». Correr la carpeta **0 · Preparación**: si alguna clave falta,
  los pasos 0.2 a 0.4 avisan (401 en vez de 404/403) antes de salir al aire.
- Cinco pestañas del navegador, **una ventana de incógnito por actor** (así no se pisan las sesiones): operador, repartidor, comercio, seguimiento
  público y Postman.
- Ensayo completo y sin tocar nada: `cd e2e && set -a && . ../.env && set +a && ITEM=101 npx playwright test -c demo/playwright.config.js`
  (verde en 7 segundos; deja capturas en `docs/pruebas/demo/`). **Después del ensayo, volver a `docker compose down -v && up`.**
- Plan B si falla la red o WildFly: las capturas de `docs/pruebas/demo/` y el informe de ejecución cubren el mismo recorrido.

## 1. El recorrido (≈ 7 minutos)

En Postman: *Run folder* **1A** (pasos 1 a 4) → pasos 5 a 8 en la web → *Run folder* **1B** (paso 9) → *Run folder* **2** (paso 10). Es el mismo pedido de punta a punta: 1B usa lo que guardó 1A, así que **no cerrar ni reiniciar Postman entre las dos**.

| # | Min | Quién | Qué se hace | Qué se ve | Qué decir (una frase) |
|---|---|---|---|---|---|
| 1 | 0:00 | **ERP** (Postman, carpeta **1A**: 1.1) | Enviar la venta | `201 Created` + `Location` | «El ERP del comercio manda cada venta a Rabbit; responde enseguida, no espera el stock.» |
| 2 | 0:45 | ERP (Postman 1.2) | Reenviar con la **misma** `Idempotency-Key` | El mismo `idPedidoExterno` | «Si la red falla y el ERP reintenta, no se duplica el pedido.» |
| 3 | 1:15 | ERP (Postman 1.3) | Consultar | `Sincronizado` + código `RB-…` + `ETag`; la pestaña **Visualize** muestra el código en grande para leerlo al pasar a la web | «Por la cola JMS ya es un pedido de verdad; el código es lo que ve quien recibe.» |
| 4 | 1:45 | **Cliente** (Postman 1.4) | Seguimiento público, sin credenciales | Solo estado y fecha; sin email ni dirección | «Quien recibe no tiene cuenta y no se le expone ningún dato personal.» |
| 5 | 2:15 | **Operador** (web) | *Pedidos* → **Confirmar** | `Confirmado` y cobro `Cobrado` | «Al confirmar se cobra al banco legado por SOAP y se asigna repartidor con lugar, todo en una transacción.» |
| 5b | 3:00 | **Quien recibe** (seguimiento público) | Pegar el código `RB-…` en *Seguimiento* → «Instrucciones para el repartidor» → **Guardar cambios** | Se guarda; después, en *Mis entregas* del repartidor, aparece «Instrucciones del cliente» | «Quien recibe deja una nota en texto libre. La IA la convierte en etiquetas de una lista cerrada; acá no hay saldo en la API, así que se ve el fallback: el pedido se guarda igual y el repartidor lee el texto original.» (ver sección 2b) |
| 6 | 3:15 | **Repartidor** (web) | *Mis entregas* → hoja de ruta → **Ya retiré el pedido** | Paradas en orden, «Abrir en Google Maps» | «Ruteo por zona y capacidad del vehículo.» |
| 7 | 4:00 | Repartidor | **Entregar pedido**: código de 4 dígitos + foto del remito | `Entregado` | «Sin código y sin foto no hay entrega: es la prueba. El código le llega por mail a quien compró.» |
| 8 | 5:00 | **Comercio** (web) | *Mis pedidos* + campana | `Entregado` y avisos | «El tópico reparte el cambio de estado a tres suscriptores: comercio, cliente y pagos.» |
| 9 | 5:45 | ERP (Postman, carpeta **1B**: 1.5 y 1.6) | Consultar de nuevo y ver el seguimiento | `ENTREGADO` en ambos |
| 10 | 6:15 | ERP (Postman, carpeta **2**) | Casos que fallan a propósito, el último: **cancelar el entregado** | `404`, `401`, `403`, `422`, `400` y `409` | «Cada rechazo es el correcto: pedido ajeno, sin credenciales, rol equivocado, clave de idempotencia reutilizada, formato inválido y una transición de estado inválida.» | «Una transición inválida se rechaza con 409; el estado está probado de punta a punta.» |

**Código de entrega en la demo.** En producción llega por mail. En el compose local no hay SMTP real, así que se lee de la base y se dice en voz alta:

```bash
docker compose exec -T db psql -U "$DB_USER" -d "$DB_NAME" -tAc \
  "select codigoentrega from pedidos where codigoseguimiento='RB-XXXXXXXXXX'"
```

## 2. Perillas de resiliencia (elegir **una** si sobra tiempo; 1–2 minutos)

| Demostración | Comando | Resultado esperado |
|---|---|---|
| **Broker caído, no se pierde nada** (Eje C) | `scripts/testing/resiliencia-broker.sh` | Los pedidos se crean igual (201); los avisos quedan pendientes en la bandeja de salida; al restaurar se publican solos. Cuatro pasos en verde. |
| **Banco caído → circuit breaker** | `docker compose exec -T wildfly /opt/jboss/wildfly/bin/jboss-cli.sh --connect "--command=/system-property=rabbit.banco.simular.caida:add(value=true)"` y confirmar 4 pedidos PREPAGO | Los 3 primeros tardan ~5 s (timeout); el 4.º falla al instante: circuito `ABIERTO` (log `[Pagos][Circuito]`). **Restaurar con `…:remove`.** |
| **Mensaje ilegible → DLQ** | perilla `rabbit.cola.simular.ilegible` y `scripts/dlq.sh listar` | El broker reintenta 5 veces y lo deja en la DLQ; el pedido igual se sincroniza por el polling. |

La demo del banco caído es la más vistosa pero deja el sistema con una perilla: **siempre** restaurarla, y no usarla en vivo si queda menos de 3 minutos.

## 2b. La funcionalidad de IA (≈ 1 minuto, dentro del paso 5b)

**Qué hace.** Quien recibe deja instrucciones (hasta 200 caracteres). Rabbit las limpia (sin teléfonos ni documentos), le pide a Claude (`claude-haiku-5-5`, 5 s de timeout) que elija
**solo de una lista cerrada** (*Llamar antes, Dejar en portería, Dejar con un vecino, Timbre no funciona, Horario restringido, Acceso difícil, Hay una mascota*), valida la respuesta
y la muestra como etiquetas arriba del texto original en la pantalla del repartidor. La IA nunca frena el alta ni escribe texto libre (ADR-066, ADR-073).

**Estado honesto en esta demo.** La cuenta de Anthropic no tiene saldo: la API contesta *«credit balance is too low»* (400). Se muestra el **fallback real**, que es justamente lo que se promete:

1. Seguimiento público: escribir *«Llamar antes de subir, el timbre no funciona y hay un perro en la entrada»* → **Guardar cambios**. Se guarda sin errores.
2. Repartidor → *Mis entregas*: la tarjeta del pedido dice **«Instrucciones del cliente: …»** con el texto original; no hay etiquetas. Es lo esperado sin saldo.
3. Prueba en vivo de la decisión: `docker compose logs wildfly --tail 30 | grep "\[IA\]"` → `[IA] Sin etiquetas: El proveedor de IA respondió 400`.
4. Mostrar la evidencia de que lo demás funciona: `docs/testing/PRUEBAS-DE-IA.md` (IA-01 a IA-15 pasan; IA-16, la respuesta real del modelo, está **sin probar** por falta de saldo) y, si sobra tiempo,
   `mvn test -Djacoco.skip=true -Dtest='EtiquetadorIaTest,ProveedorClaudeTest,ClasificadorIaTest'` (45 pruebas, sin clave y con proveedor falso: válido, inválido, caído, lento, prompt injection, datos personales).

**Qué decir.** «Con saldo, las etiquetas aparecen arriba del texto. Lo que verificamos es lo importante para producción: si la IA falla, tarda o intenta que escriba otra cosa, el flujo no se rompe y la persona igual ve el texto de quien recibe.»

**Con saldo (si se carga antes de presentar).** Poner la clave en `.env` (`ANTHROPIC_API_KEY`), `docker compose up -d` y repetir el paso 1: en el paso 2 aparecen *Llamar antes*, *Timbre no funciona* y *Hay una mascota*.

## 3. Resiliencia por Postman: casos que fallan a propósito (carpeta 2, ≈ 1,5 minutos)

Se corre **después de 1B** con *Run folder* (usa el pedido de la demo). Siete requests, cada uno tiene que rechazarse:

| Request | Qué demuestra | Esperado |
|---|---|---|
| 2.1 | Idempotencia: misma `Idempotency-Key` con **otro cuerpo** | `422` |
| 2.2 | **Cancelar un pedido ya entregado** (patrón State) | `409` Problem Details |
| 2.3 | BOLA: el ERP de **otro comercio** consulta mi pedido | `404` |
| 2.4 | Sin credenciales | `401` + `WWW-Authenticate: Basic` |
| 2.5 | BFLA: un usuario con rol COMERCIO llama a la API del ERP | `403` |
| 2.6 | Dirección vacía | `400` que nombra el campo a corregir |
| 2.7 | Pedido inexistente | `404` en Problem Details |

La colección completa (con Eje C y Eje D: SOAP, concurrencia, mass assignment, inyección, XXE, fuerza bruta, CORS, TLS) sigue en `docs/pruebas/Rabbit-Presentacion.postman_collection.json`
(se genera con `python3 scripts/demo/generar_coleccion.py`) por si la cátedra pide más.

Verificado el 29/11/2026 contra un compose recién levantado: **0 + 1A** (8 requests, 19 aserciones), **web con Playwright sobre el mismo pedido**, **1B + 2** (10 requests, 20 aserciones), 0 fallas.
Una corrida completa con Newman falla en 1B si no se hizo antes la parte web; es lo esperado.

## 4. Si algo sale mal

| Síntoma | Qué hacer |
|---|---|
| Postman da error de certificado | *Settings → General → SSL certificate verification: OFF* |
| 1B falla en 1.5 (sigue PENDIENTE) | Todavía no se hizo la parte web con **ese** pedido: comparar el código `RB-…` de la fila con el que mostró 1.3 |
| 1.3 no llega a «Sincronizado» | El consumidor de la cola tarda 1–2 s: reintenta solo hasta 25 veces. Si no llega: `docker compose logs wildfly --tail 50` |
| «Confirmar» deja el pedido Pendiente | Sin repartidor con lugar el pedido va a la **lista de espera** (ADR-037) y no se cobra: es el comportamiento correcto; usar un pedido nuevo. |
| Quedó la perilla del banco | `…/system-property=rabbit.banco.simular.caida:remove` |
| Todo mal | `docker compose down -v && docker compose up -d` y mostrar las capturas de `docs/pruebas/demo/` |

## 5. Frases de cierre de la demo

- «Lo que vieron pasó por cinco actores, dos integraciones SOAP/REST, una cola, un tópico y una transacción, y lo verificamos con las mismas pruebas que están en el CI.»
- «Los límites que conocemos: autenticación por sesión y Basic en lugar de JWT (ADR-067), SMTP real solo con red, y el modelo de tarifas es una propuesta del equipo.»
