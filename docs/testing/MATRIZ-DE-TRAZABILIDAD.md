# Matriz de trazabilidad

Entregable 2 de los *Criterios de Testing* (Clase 15). Cada historia de usuario (HU) llega a sus criterios de
aceptación (CA), sus casos de prueba (CP, ver [ESPECIFICACION-DE-CASOS.md](ESPECIFICACION-DE-CASOS.md)), la prueba
automatizada que la cubre (clase o ruta), el resultado, la evidencia y el defecto vinculado, si lo hay.

Resultados: corrida del CI sobre el commit `e57a623`, al que apunta la etiqueta `v1.0-final` (29/11/2026: 1281 pruebas unitarias, 51 de integración, Newman, contrato y 25 E2E, todos en verde). Las clases de prueba que cita esta matriz se verificaron una por una contra el código actual (las 66 existen). **«Sin ejecutar (manual)»**
significa que la HU solo tiene prueba manual y todavía no se ejecutó: no es un pase (las pruebas manuales y exploratorias del 10/11/2026 están descritas en el [informe de ejecución](INFORME-DE-EJECUCION.md), punto 6, pero no se asignaron historia por historia). Las pruebas manuales se
ejecutan con [FLUJO-DE-PRUEBAS.md](../pruebas/FLUJO-DE-PRUEBAS.md) y el resultado se anota acá y en el Trello del equipo.

**Alcance del resultado:** es por historia, no criterio por criterio. «Pasa» quiere decir que las pruebas automatizadas de
la fila pasaron en el CI; no distingue qué criterio cubre cada una (eso lo dice la columna de pruebas).

| HU | Historia | MoSCoW | CA → CP | Prueba automatizada (clase / ruta / escenario) | Resultado | Evidencia | Defecto |
|---|---|---|---|---|---|---|---|
| HU-01 | Enviar un pedido a Rabbit | Must | 01.1–01.5 | `ApiRestIT` (alta 201, idempotencia, 422 misma clave, 400 sin clave y por campo, campos ignorados), `PedidoExternoRequestTest`, `HuellaDePedidoTest`, `NumerosEstrictosTest`, `MejorasUltimaMillaIT` (fecha prometida, email, teléfono), `PedidosEnSegundoPlanoTest` (01.5), Schemathesis | Pasa (CI, `e57a623`) | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) | CON-02 |
| HU-02 | Saber cómo terminó un pedido | Must | 02.1–02.4 | `ApiRestIT` (404 inexistente, otro comercio 404, 304/ETag), `EtagDelPedidoExternoTest`, `PedidosExternosResourceTest` | Pasa (CI, `e57a623`) | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) | CON-01 |
| HU-03 | Cancelar un pedido | Should | 03.1–03.4 | `ApiRestIT` (cancelar idempotente, 412), `ReglaDeCancelacionTest`, `TransicionesInvalidasDevuelven409Test` | Pasa (CI, `e57a623`) | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) | CON-01 |
| HU-04 | Seguir mi pedido sin registrarme | Must | 04.1–04.4 | `ApiRestIT` (seguimiento sin login, inyección), `MejorasUltimaMillaIT.elSeguimientoPublicoNoMuestraAQuienRecibe`, `EstimacionDeLlegadaTest`, E2E-3, MAN-2 (local 29/11) | Pasa (CI, `e57a623`) | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) | — |
| HU-05 | Enterarme de cada novedad por mail | Should | 05.1–05.4 | `NotificacionesServiciosTest`, `TextosAlDestinatarioTest`, `AvisosDeFallaTest`, `ConfiguracionSmtpTest`, `DatosPersonalesTest` | Pasa (CI, `e57a623`) | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) | — |
| HU-06 | Seguir mis pedidos y sus avisos | Should | 06.1–06.4 | E2E-4, E2E-5, SEG-1, `TextosAlComercioTest` | Pasa (CI, `e57a623`) | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) | — |
| HU-07 | Ver la prueba de entrega o de la visita fallida | Should | 07.1–07.3 | `RemitosTest`, `EvidenciaDeVisitaTest`; 07.3 probado en vivo el 02/11 (404 a otro comercio y repartidor) | Automatizado: pasa (CI, `e57a623`). Manual: sin ejecutar | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) + manual pendiente | — |
| HU-08 | Ver mi stock en los depósitos | Could | 08.1–08.3 | `ConsultaStockServiceTest`, E2E-14 (08.1 y 08.2 (local 29/11)); 08.3 manual | Automatizado: pasa (CI, `e57a623`). Manual: 08.3 sin ejecutar | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) + manual pendiente | — |
| HU-09 | Administrar mis puntos de picking | Could | 09.1–09.3 | `ComercioServiceTest`, E2E-14 y MAN-4 (09.1 y 09.2 (local 29/11)); 09.3 probado en vivo el 02/11 | Pasa (CI, `e57a623`; 09.1 y 09.2 también en E2E-14 y MAN-4, local 29/11) | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) | — |
| HU-10 | Saber cuánto me cobra Rabbit | Could | 10.1–10.3 | `LiquidacionesTest`, `TarifaMensualTest` | Pasa (CI, `e57a623`) | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) | — |
| HU-11 | Medir cómo me entregan | Could | 11.1–11.3 | `CalculoDeIndicadoresTest`, `IndicadoresDTOTest` | Pasa (CI, `e57a623`) | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) | — |
| HU-12 | Saber en qué orden hacer el recorrido | Must | 12.1–12.4 | `OrdenDeRecorridoTest`, `NominatimTest`, `RuteoServiciosTest` | Pasa (CI, `e57a623`) | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) | — |
| HU-13 | Marcar que retiré el pedido | Must | 13.1–13.3 | `PedidoServiceTest`, `CodigoDeEntregaTest`, `EstadoPedidoTest` | Pasa (CI, `e57a623`) | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) | — |
| HU-14 | Registrar la entrega con remito y código | Must | 14.1–14.4 | `RemitosTest`, `CodigoDeEntregaTest`, `PedidoServiceTest`, `PagoServiceTest` (acreditación contra entrega) | Pasa (CI, `e57a623`) | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) | — |
| HU-15 | Registrar una entrega fallida | Should | 15.1–15.4 | `IntentosDeEntregaTest`, `EvidenciaDeVisitaTest`, `PagoServiceTest` (anulación) | Pasa (CI, `e57a623`) | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) | — |
| HU-16 | Dar de alta y mantener los comercios | Must | 16.1–16.3 | `ComercioServiceTest`, E2E-2, MAN-5 (local 29/11) | Pasa (CI, `e57a623`) | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) | — |
| HU-17 | Cargar y corregir el stock de un depósito | Must | 17.1–17.4 | `ReglasDeStockTest`, `MovimientosDeStockTest`, `CategoriaDeTamanoTest`, E2E-12 y MAN-6 (local 29/11) | Pasa (CI, `e57a623`) | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) | — |
| HU-18 | Reservar stock para un pedido | Should | 18.1–18.3 | `MovimientosDeStockTest`; manual (vencimiento a los 5 min) | Automatizado: pasa (CI, `e57a623`). Manual: sin ejecutar | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) + manual pendiente | — |
| HU-19 | Confirmar un pedido | Must | 19.1–19.6 | `PedidoServiceTest`, `AsignacionPorCapacidadTest`, `HoraDeCorteTest`, `CircuitBreakerBancoTest`, `BancoClientTest`, `PagoServiceTest`, `TransicionesInvalidasDevuelven409Test`, E2E-2; 19.3 y 19.5 probados en vivo el 02/11 | Automatizado: pasa (CI, `e57a623`). Manual: sin ejecutar | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) + manual pendiente | — |
| HU-20 | Cancelar un pedido | Must | 20.1–20.3 | `ReglaDeCancelacionTest`, `PedidoServiceTest`, `PagoServiceTest` | Pasa (CI, `e57a623`) | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) | — |
| HU-21 | Derivar un pedido a un transportista | Could | 21.1–21.3 | `TransportistaServiceTest`, `SeguimientoYCancelacionesDeEnviosTest`, `SimuladorDeEnviosTest` | Pasa (CI, `e57a623`) | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) | — |
| HU-22 | Despachar por zona | Could | 22.1–22.3 | `RuteoServiciosTest`, `CodigosPostalesTest` | Pasa (CI, `e57a623`) | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) | — |
| HU-23 | Administrar la flota de repartidores | Must | 23.1–23.3 | `RepartidorServiceTest`, `CapacidadRepartidorTest`, `AsignacionPorCapacidadTest`, E2E-13 (local 29/11) | Pasa (CI, `e57a623`) | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) | — |
| HU-24 | Seguir las entregas del día | Should | 24.1–24.4 | SEG-2 (mapa como texto); manual | Automatizado: pasa (CI, `e57a623`). Manual: sin ejecutar | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) + manual pendiente | SEG-01 |
| HU-25 | Medir la operación | Could | 25.1–25.3 | `CalculoDeIndicadoresTest` | Pasa (CI, `e57a623`) | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) | — |
| HU-26 | Probar un pedido sin un ERP | Could | 26.1–26.3 | `PedidoServiceTest`; manual | Automatizado: pasa (CI, `e57a623`). Manual: sin ejecutar | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) + manual pendiente | — |
| HU-27 | Administrar las cuentas | Must | 27.1–27.5 | `UsuarioServiceTest`, `ClavesTest`, `LimiteDeIntentosTest`, `LoginBeanTest`, `SeguridadIT` (429), E2E-1 | Pasa (CI, `e57a623`) | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) | — |
| HU-28 | Liquidar el mes a los comercios | Must | 28.1–28.3 | `LiquidacionesTest`, `TarifaMensualTest`, `PagoServiceTest` | Pasa (CI, `e57a623`) | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) | — |
| HU-29 | Retirar el pedido en un depósito | Should | 29.1–29.5 | `ReglaDeRetiroTest`, `EstadoDelPedidoTest`; 29.5: `PlazoDeRetiroTest`, `VencimientoDeRetirosTest` | Pasa (CI, `e57a623`; 29.5 en `73094da`) | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980), [CI 29.5](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) | — |
| HU-30 | Calificar la entrega | Could | 30.1–30.3 | `ReglaDeCalificacionTest` | Pasa (CI, `e57a623`) | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) | — |
| HU-31 | Cambiar algo de la entrega | Should | 31.1–31.3 | `ReglaDeOpcionesDeEntregaTest` | Pasa (CI, `e57a623`) | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) | — |
| HU-32 | Etiquetar los bultos y retirar escaneando | Could | 32.1–32.3 | `BultosTest`; manual (impresión y escaneo) | Automatizado: pasa (CI, `e57a623`). Manual: sin ejecutar | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) + manual pendiente | — |
| HU-33 | Anunciar mercadería al depósito | Should | 33.1–33.3 | `ReglaDeRecepcionTest`, `OrdenDeRecepcionDTOTest`, MAN-3 (local 29/11) | Pasa (CI, `e57a623`) | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) | — |
| HU-34 | Registrar lo que llegó al depósito | Should | 34.1–34.3 | `ReglaDeRecepcionTest`, `MovimientosDeStockTest` | Pasa (CI, `e57a623`) | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) | — |
| HU-35 | Cobrar el almacenamiento | Could | 35.1–35.3 | `CategoriaDeTamanoTest`, `UnidadesDiaTest`, `TarifaMensualTest` | Pasa (CI, `e57a623`) | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) | — |
| HU-36 | Días gratis y recargo por stock antiguo | Could | 36.1–36.3 | `PoliticaDeAlmacenamientoTest`, `TarifaMensualTest`, `AlmacenamientoDelMesTest`, `MovimientosDeStockTest` | Pasa (CI, `73094da`) | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) | — |
| HU-37 | Clasificar con IA el comentario de una calificación | Could | 37.1–37.3 | `ClasificadorIaTest`, `ProveedorClaudeTest`, `ClasificacionDeComentariosTest` | Pasa (CI, `73094da`) | [CI](https://github.com/feliforte14/Rabbit/actions/runs/46264204980) | Sin probar contra la API real (falta la clave) |

## Resumen

- HU en el alcance: **37**; casos de prueba (CP): **130**.
- Con prueba automatizada que pasa: **29** HU. Mixtas (automatizada y manual): **8**. Solo manual, sin ejecutar: **0**.
- Cada HU del alcance tiene al menos un criterio y un caso (sin huecos en HU → CA → CP).
- Ninguna HU «Must» tiene un criterio fallado en la última corrida automatizada.
