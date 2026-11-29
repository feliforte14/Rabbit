# Informe de ejecución

Entregable 4 de los *Criterios de Testing y Aseguramiento de Calidad* (Clase 15). **Versión probada: `main` en `029594d`** (29/11/2026). La etiqueta `v1.0-final` apunta a un commit posterior que solo cambia documentación. Todo lo de los puntos 1 a 7 se midió sobre ese commit, salvo que se
indique otra fuente. Las mediciones anteriores (`b696023` el 03/11, `62f1fd1` el 08/11 y `7ba59bf` el 10/11) están al final, en el
historial, y **no valen** donde difieren de lo de acá.

Evidencia (corridas sobre `029594d`):
[CI](https://github.com/feliforte14/Rabbit/actions/runs/46271926506) ·
[Seguridad](https://github.com/feliforte14/Rabbit/actions/runs/46271926533) ·
[Carga](https://github.com/feliforte14/Rabbit/actions/runs/46271926532) ·
[CodeQL](https://github.com/feliforte14/Rabbit/actions/runs/46271926927) ·
[Estabilidad (3 vueltas)](https://github.com/feliforte14/Rabbit/actions/runs/46272639367)

## 1. Totales por nivel

| Nivel | Ejecutados | Pasados | Fallados | Bloqueados | Observaciones |
|---|---|---|---|---|---|
| Unitario (JUnit 5) | 1281 | 1281 | 0 | 0 | 0 omitidos |
| Integración (`*IT`, REST Assured) | 51 | 51 | 0 | 0 | `ApiRestIT` 24, `SeguridadIT` 20, `MejorasUltimaMillaIT` 7; contra el sistema real levantado con compose |
| API (Newman) | 50 requests | 71 aserciones, todas | 0 | 0 | Colección en `docs/pruebas/` |
| Contrato REST (Schemathesis) | 847 casos generados | 847 | 0 | 0 | 6 omitidos por la propia herramienta; semilla fija (ver CON-02 y TST-01) |
| Contrato SOAP (WSDL) | Job «Contrato (OpenAPI y WSDL)» | pasa | 0 | 0 | |
| Punta a punta (Playwright) | 42 | 42 | 0 | 0 | 11 flujos (E2E-1 a 11), 6 de seguridad (SEG-1 a 6) y 8 pantallas con axe, más **17 agregadas el 29/11/2026**: E2E-12 a 14 y SEG-7 a 9 (11) y MAN-1 a 6, la prueba del manual de usuario (6) |
| Accesibilidad (axe) | 8 pantallas | 8 | 0 | 0 | El CI corta ante cualquier violación (WCAG 2.2 AA) |
| Seguridad automatizada | ZAP baseline, ZAP API activo, Trivy, OSV, gitleaks, CodeQL | todas | 0 | 0 | Detalle en el [informe de seguridad](../seguridad/INFORME-SEGURIDAD.md) |
| Manual / exploratoria | **Parcial** (10/11/2026) | — | — | — | Ver el punto 6 |

## 2. Cobertura

Medida con JaCoCo (`mvn verify`, job «Build, tests y cobertura») sobre los paquetes `*.negocio`, que es la capa de negocio:

| Métrica | Medido | Mínimo | Resultado |
|---|---|---|---|
| Cobertura de líneas, capa de negocio | **98,2 %** | 80 % | Cumple |
| Cobertura de ramas, capa de negocio | **92,1 %** | 70 % | Cumple |
| Cobertura de líneas / ramas, todo el código | 71,9 % / 70,7 % | — | Informativo: incluye vistas, DTO y simuladores |

## 3. Mutación (PIT)

Sobre `com.rabbit.*.negocio.*` y `com.rabbit.*.datos.model.*`, en el job «Mutación (PIT)» del CI (8 min 23 s):

| Métrica | Valor |
|---|---|
| Mutantes detectados | **2526 de 2853 (88,5 %)**, mínimo exigido 60 % |

## 4. Análisis estático

CodeQL en verde sobre el commit. SonarCloud, **leído de su API pública el 29/11/2026** (proyecto `feliforte14_Rabbit`, rama `main`):

| Criterio de la cátedra | Umbral | Medido sobre **todo** el proyecto | Resultado |
|---|---|---|---|
| Quality Gate | Aprobado | **OK** | Cumple |
| Bugs | 0 Blocker/Critical | **0 bugs** | Cumple |
| Vulnerabilidades | 0 | **0** | Cumple |
| Rating de confiabilidad / seguridad / mantenibilidad | A / A | **A / A / A** | Cumple |
| Duplicación | ≤ 3 % | 0,7 % | Cumple |
| Security hotspots revisados | 100 % | 100 % | Cumple |
| Issues Blocker o Critical, de cualquier tipo | — | **0 Blocker y 0 Critical** (SON-08 desapareció tras el análisis de `aabf174`) | Cumple |
| Cobertura (todo el proyecto / código nuevo) | — | 71,5 % / 93,8 % | Informativo |

**El Blocker es SON-08.** Se encontró el 29/11/2026 al preparar este informe: el informe anterior decía 0 issues Blocker y el análisis
de SonarCloud tenía 1 abierto desde el 10/11/2026 (el campo `timeout` y la constante `TIMEOUT` de `ProveedorClaude`, que entró con el
gateway de IA). Es de tipo *code smell*, no un bug, así que no rompe el criterio de «0 bugs Blocker/Critical» ni el Quality Gate, pero es el
mismo tipo que SON-06 y se trató igual: se **corrigió en el código** (la constante pasó a `TIMEOUT_POR_DEFECTO`, con 45 pruebas de
las clases de IA en verde) y se registró en el [registro de defectos](REGISTRO-DE-DEFECTOS.md). **Confirmado el 29/11/2026:** el análisis de SonarCloud sobre `aabf174` (leído de su API) da 0 issues Blocker y 0 Critical, con el Quality Gate en OK.

**Code smells: 224 abiertos**, el resto de severidad menor y dejados a propósito. La gran mayoría son `java:S6813` (inyección por campo), que es
la convención de Jakarta EE (los EJB no admiten inyección por constructor y las pruebas usan `@InjectMocks`); algunos están en
`qrcode.js`, una librería de terceros copiada al repositorio; y uno es `java:S8786` en `FormatoDeEmailTest`, que conserva a propósito la
expresión regular anterior para comparar sus resultados con los del código nuevo. Los criterios de la cátedra no piden cero code smells.

**Cobertura en SonarCloud.** Se excluyó `src/main/webapp/resources/**` solo de la métrica de cobertura (sigue analizándose para bugs y
vulnerabilidades), porque SonarCloud no mide cobertura de JavaScript y un cambio de versión de la carpeta contaba 1330 líneas como código
nuevo sin cobertura. La cobertura de la capa de negocio (punto 2) la mide JaCoCo y no cambia. El Quality Gate por defecto de SonarCloud evalúa el
código nuevo, y por eso salía verde en cada PR aunque el proyecto tuviera issues viejos: por eso también se mide el proyecto completo.
Captura del tablero de SonarCloud (Quality Gate aprobado), pedida como evidencia: [docs/testing/evidencia/sonarcloud-quality-gate-2026-11-29.jpg](evidencia/sonarcloud-quality-gate-2026-11-29.jpg), con las del CI y de Estabilidad en la misma carpeta.

## 5. Rendimiento, accesibilidad y estabilidad

**Carga (k6, 50 usuarios, 5 minutos):**

| Endpoint | Mediana (ms) | p95 (ms) | Máximo (ms) |
|---|---|---|---|
| Alta del ERP (POST) | 79 | 88 | 299 |
| Consulta del ERP (GET) | 72 | 79 | 111 |
| Seguimiento público (GET) | 3 | 5 | 30 |
| Todos | 3 | 73 | 304 |

16264 requests (47,0 por segundo) y **0,00 % de errores**. Umbrales: p95 < 500 ms y errores < 1 %. Cumple.

**Accesibilidad (Lighthouse):** **100** en accesibilidad y **100** en buenas prácticas en las 9 pantallas medidas (login, seguimiento,
inicio, pedidos, liquidaciones e indicadores del personal, y mis-pedidos, mis-liquidaciones y mis-indicadores del comercio), sin
auditorías que fallen. Mínimo exigido: 90.

| Medida | Resultado | Umbral |
|---|---|---|
| Workflow CI | 6 min 25 s (incluye la mutación, que en un PR se saltea) | pipeline ≤ 15 min |
| Workflow Seguridad | 3 min 59 s | |
| Workflow Carga | 7 min 19 s | |
| Pruebas inestables | **0** en las 3 vueltas del workflow Estabilidad (16 min 48 s), en verde sobre `029594d` | 0 |

El workflow Estabilidad corre la suite completa 3 veces seguidas y compara cada prueba: una que cambie de resultado entre vueltas se
reporta como inestable.

**Una prueba sensible a la carga (observación del 29/11/2026).** Al correr `mvn test` en la máquina local, con el emulador de Android,
Chrome y Docker en marcha (carga promedio de 8), falló dos veces `DatosPersonalesTest.unTextoLargoSinArrobaSeProcesaAlInstante`, que
exige procesar 300.000 caracteres en menos de 2 s (con un tope de tiempo es una prueba de rendimiento). Sola pasa 3 de 3 y en el CI pasa
en todas las vueltas. No se cambió el código desde la corrida que pasó, así que se interpretó como sensible a la carga de la máquina, no como un defecto. **Confirmado después:** con la máquina en reposo (carga 1,5), `mvn test` dio **1281 de 1281 sin ninguna falla**, incluida esa prueba.

## 6. Pruebas manuales y exploratorias

Se hicieron el 10/11/2026 contra el sistema levantado con Docker; los pasos están en [FLUJO-DE-PRUEBAS.md](../pruebas/FLUJO-DE-PRUEBAS.md).

- **Demo de punta a punta:** ERP → pedido → confirmación → repartidor → entrega → seguimiento y calificación; con el banco caído (tres
  fallas lentas y la cuarta al instante por el circuito abierto, luego recuperación) y con un prepago que el banco rechaza (más de $500.000).
- **Exploratoria:** doble clic en Confirmar, dos administradores confirmando el mismo pedido a la vez, volver atrás tras cerrar sesión,
  recargar tras confirmar, ocho pedidos simultáneos sobre un producto con tres unidades (3 sincronizados y 5 descartados, sin stock
  negativo) e inyección (XSS, SQL, 6000 caracteres y unicode) en 13 pantallas. Salieron **EXP-01** y **EXP-02**, corregidos el mismo día.
  El 12/11/2026 la prueba de punta a punta con Gmail como servidor de correo encontró **EXP-03**.
- **Flujo manual:** secciones 1, 1b, 2.1, 2.4, 6b, 6c, 7, 7b, 8, 10 (remito, liquidación de un mes cerrado, eliminar), 11 (devolución a
  depósito y hora de corte), 12 (validaciones de la API, fecha prometida, indicadores), 13 (los diez motivos, validaciones y evidencia de la
  visita) y 14 (geocodificación y hoja de ruta por distancia).
- **Resiliencia del broker** (08/11/2026): se forzó que el tópico rechazara envíos y se dieron de alta pedidos; se crearon igual, con su aviso
  pendiente, y al restaurarlo el timer los publicó. Un mensaje roto tuvo exactamente 5 intentos y quedó en la DLQ; `scripts/dlq.sh reprocesar`
  lo devolvió a su cola (ver H1).
- **Demo en vivo y desafío de heterogeneidad:** el equipo confirmó el 29/11/2026 que ensayó ambos.

### Lo que antes figuraba como «sin ejecutar» y se automatizó el 29/11/2026

Se corrieron contra el sistema levantado con Docker, en local y, desde `029594d`, también en el job «E2E y accesibilidad» del CI. Archivos: `e2e/tests/pendientes.spec.js`, `e2e/tests/manual.spec.js` y `scripts/testing/resiliencia-broker.sh`.

| Antes sin ejecutar | Prueba | Resultado |
|---|---|---|
| Alta de depósito y de stock por pantalla, con el peso visible (FLUJO 2.2 y 10.1) | `E2E-12` | Pasa |
| Alta de un repartidor y cambio de su capacidad (FLUJO 2.3 y 10.2, la parte de pantalla) | `E2E-13` | Pasa |
| Punto de picking del comercio y su stock de solo lectura (FLUJO 3) | `E2E-14` | Pasa |
| Inyección SQL, XSS, expresión EL y texto de 6000 caracteres en formularios JSF (criterio SEC 5, estaba NO VERIFICABLE) | `SEG-7` (6 cargas en el alta de depósito), `SEG-8` (punto de picking) y `SEG-9` (login) | 8 de 8 pasan: nada se ejecuta, no hay error 500 y el texto enorme se rechaza con un mensaje |
| Prueba del manual de usuario (criterio del Eje A) | `MAN-1` a `MAN-6`: ingresar (2.1), seguir un pedido (4.1), anunciar mercadería (5.3), puntos de picking (5.4), comercios (7.7) y depósitos y stock (7.8), usando solo los textos que nombra el manual | 6 de 6 pasan: no hay defectos de documentación en esas tareas. Se comprobó que la prueba puede fallar: con un texto alterado a propósito, falla |
| Apagar el broker de verdad (criterio del Eje C) | `scripts/testing/resiliencia-broker.sh`: pausa las 3 suscripciones del tópico y le pone un límite de 1 byte (el envío falla), da de alta 4 pedidos y restaura | Pasa: los 4 pedidos se crearon (201), 3 avisos quedaron pendientes con 5 reintentos contados, al restaurar los publicó el timer y llegaron las 4 notificaciones |

Las 42 pruebas E2E (25 existentes y 17 nuevas) se corrieron **3 veces seguidas en local**, la primera sobre la semilla limpia y las otras dos sobre la base ya usada: **42 de 42 las tres veces**, sin pruebas inestables.

## 7. Qué falta ejecutar y límites honestos

- **Pruebas manuales** que siguen sin ejecutar: la asignación de dos pedidos al mismo vehículo según la capacidad (10.2; la regla está cubierta por
  `CapacidadRepartidorTest` y `AsignacionPorCapacidadTest`, pero no hay una prueba de pantalla), el mapa y el horario estimado desde el celular
  (10.4 y 12.5) y la segunda visita fallida. Son los 28 casos «Parcial» de la [especificación](ESPECIFICACION-DE-CASOS.md).
- **Resiliencia con el broker:** el script `resiliencia-broker.sh` la prueba con un broker real y corre en el job «E2E y accesibilidad» del CI desde `029594d`. No apaga el proceso del broker entero: simula el corte con un límite en el tópico y pausando sus suscripciones.
- **Formularios JSF:** inyección y XSS probados en el alta de depósito, el punto de picking y el login (SEG-7 a 9) y a mano en 13 pantallas
  (10/11/2026). Las demás pantallas no tienen una prueba automatizada propia.
- **IA:** el gateway se probó con un servidor HTTP propio y con la API real en modo fallback (26/11/2026, sin saldo en la cuenta);
  **no se probó una respuesta real de Claude** (ver [PRUEBAS-DE-IA.md](PRUEBAS-DE-IA.md)).


## 8. Conclusión

Sobre lo automatizado, **cumplen todos los umbrales medidos**: cobertura (98,2 % y 92,1 %), mutación (88,5 %), rendimiento (p95 73 ms, 0 % de
errores), tiempos (CI en 6 min 25 s), estabilidad (3 vueltas sin pruebas inestables), accesibilidad (100) y análisis estático (Quality Gate OK, 0
bugs, 0 vulnerabilidades). Eso no equivale a «el sistema está probado de punta a punta»: lo manual y la resiliencia con el broker real siguen
siendo parciales. No hay defectos abiertos (SON-08 se corrigió y se confirmó en SonarCloud): ver el
[registro de defectos](REGISTRO-DE-DEFECTOS.md).

## Historial de mediciones (conservado)

Lo que sigue se midió antes y se deja por trazabilidad; **no vale donde difiere de los puntos 1 a 8**. Resumen:

| Fecha | Commit | Unitarias | Cobertura de negocio (líneas / ramas) | Mutación | Qué cambió |
|---|---|---|---|---|---|
| 03/11/2026 | `b696023` | 1022 | 97,7 % / 91,8 % | 88 % | Correcciones de SonarCloud (SON-01 a SON-07) |
| 08/11/2026 | `62f1fd1` | 1042 | 97,8 % / 91,8 % | 88 % | Bandeja de salida y DLQ (RES-01 y RES-02) |
| 10/11/2026 | `7ba59bf` | 1169 | 98,1 % / 92,1 % | 88 % | Mails, días gratis, gateway de IA |
| **29/11/2026** | **`029594d`** | **1281** | **98,2 % / 92,1 %** | **88,5 %** | Versión final |

### H1. Resiliencia del broker (PR #24, 08/11/2026), medido sobre `62f1fd1`

Una auditoría contra el eje C de los criterios encontró dos huecos (RES-01 y RES-02 del
[registro de defectos](REGISTRO-DE-DEFECTOS.md)), corregidos en la PR #24 (ADR-063 y ADR-064):

- **RES-01:** con el broker caído, el aviso de cambio de estado se perdía (solo un warning en el log), y con él el cobro
  contra entrega y la notificación. Ahora el aviso se guarda en `eventos_estado_pedido` en la misma transacción del
  cambio, se manda después del commit y un timer reenvía lo pendiente cada 15 s.
- **RES-02:** un mensaje ilegible se consumía y se perdía. Ahora el consumidor lo relanza, el broker reintenta 5 veces
  (2 s entre intentos) y lo manda a la DLQ.

Lo que se midió sobre `62f1fd1` (el merge de la PR #24 en `main`):

| Medida | Resultado | Fuente |
|---|---|---|
| Pruebas unitarias | 1042 ejecutadas, 0 fallos, 0 omitidas (eran 1022: 20 nuevas) | `mvn verify`, local y CI |
| Integración (`*IT`) | 51 de 51 | [CI](https://github.com/feliforte14/Rabbit/actions/runs/42524223722) |
| Cobertura de la capa de negocio | 97,8 % de líneas (3728 de 3811) y 91,8 % de ramas (1927 de 2099) | JaCoCo |
| Mutación (PIT) | **88 %**: 2286 de 2599 mutantes detectados (mínimo 60 %); test strength 90 %; cobertura de líneas de las clases mutadas 97 % (4396 de 4549); 47 mutantes sin cobertura | job «Mutación (PIT)» del [CI](https://github.com/feliforte14/Rabbit/actions/runs/42524223722) |
| SonarCloud, todo el proyecto | Quality Gate **OK**; 0 bugs; 0 vulnerabilidades; ratings A de confiabilidad, seguridad y mantenibilidad; duplicación 0,7 %; hotspots revisados 100 %; 0 issues Blocker o Critical | SonarCloud, análisis de `62f1fd1` |
| Workflows CI, Seguridad y Carga | Los tres en verde, todos los jobs | [CI](https://github.com/feliforte14/Rabbit/actions/runs/42524223722) · [Seguridad](https://github.com/feliforte14/Rabbit/actions/runs/42524223692) · [Carga](https://github.com/feliforte14/Rabbit/actions/runs/42524223781) |

Los code smells abiertos pasaron de 206 a **210**: las cuatro clases nuevas inyectan por campo (`java:S6813`), la misma
convención de Jakarta EE que explica los otros 201 del punto 4. Son de severidad menor y quedan a propósito.

La primera versión de la PR (`ce08854`) falló el Quality Gate de SonarCloud por la cobertura del código nuevo (78,8 %
contra el 80 % mínimo: faltaba probar el repositorio de la bandeja). Se agregó `EventoEstadoRepositoryTest` y pasó.

Prueba manual con la aplicación levantada con Docker (no automatizada): se forzó que el tópico rechazara envíos
(dirección llena) y se dieron de alta pedidos: se crearon igual, sus avisos quedaron pendientes con los reintentos
contados y, al restaurar el tópico, el timer los publicó y llegaron las notificaciones. Un mensaje roto enviado a la
cola tuvo exactamente 5 intentos y quedó en la DLQ con su cola de origen; `scripts/dlq.sh reprocesar` lo devolvió a la
cola y volvió a la DLQ por seguir roto. Uno roto en el tópico llegó a la DLQ desde las suscripciones de Notificaciones
(la de Pagos filtra por estado y no lo recibe).

### H2. Cambios y mediciones del 10/11/2026, sobre `7ba59bf`

Después del punto 9 entraron a `main` las PR #26 (mails HTML, avisos de cambio de entrega, vencimiento de retiros, reintento
de mails), #27 (días gratis y recargo por stock antiguo, ADR-065), #28 (correcciones de la prueba exploratoria) y #29
(gateway de IA, ADR-066, y `session-timeout` explícito). La etiqueta `v1.0-testing` apunta a `7ba59bf` (PR #28).

| Medida | Resultado | Fuente |
|---|---|---|
| Pruebas unitarias | **1169** ejecutadas, 0 fallos, 0 omitidas (eran 1042) | `mvn verify`, local |
| Cobertura de la capa de negocio | **98,1 %** de líneas (4103 de 4181 sobre `7ba59bf`) y **92,1 %** de ramas | JaCoCo, local |
| Cobertura del gateway de IA (`integracion.ia`) | 90 % a 95 % de líneas por clase | JaCoCo, local |
| Punta a punta (Playwright) | **24 de 24**: 11 flujos (E2E-1 a 11), 5 de seguridad (SEG-1 a 5) y 8 pantallas con axe | local, contra el compose |
| CI, Seguridad, Carga y Estabilidad sobre `7ba59bf` | Los cuatro en verde, todos los jobs: [CI](https://github.com/feliforte14/Rabbit/actions/runs/42872802861) · [Seguridad](https://github.com/feliforte14/Rabbit/actions/runs/42872808400) · [Carga](https://github.com/feliforte14/Rabbit/actions/runs/42872815161) · [Estabilidad](https://github.com/feliforte14/Rabbit/actions/runs/42872820718) | GitHub Actions |
| CI, Seguridad y Carga sobre `73094da` (con el gateway de IA) | Los tres en verde: [CI](https://github.com/feliforte14/Rabbit/actions/runs/42885588643) · [Seguridad](https://github.com/feliforte14/Rabbit/actions/runs/42885594490) | GitHub Actions |

Los jobs de mutación (PIT) y SonarCloud pasaron su compuerta en esas corridas; **los porcentajes exactos no se volvieron a leer
después del punto 9** (88 % de mutación y 94,6 % de cobertura nueva en Sonar eran los vigentes sobre `5480583`): hay que
releerlos de la corrida antes de citarlos en el informe final.

**Prueba exploratoria y manual del 10/11/2026** (contra el sistema levantado con Docker; los pasos están en
[FLUJO-DE-PRUEBAS.md](../pruebas/FLUJO-DE-PRUEBAS.md)):

- **Demo de punta a punta:** ERP → pedido → confirmación → repartidor → entrega → seguimiento y calificación; con el banco
  caído (tres fallas lentas y la cuarta al instante por el circuito abierto, luego recuperación) y con un prepago que el banco
  rechaza (más de $500.000).
- **Exploratoria:** doble clic en Confirmar, dos administradores confirmando el mismo pedido a la vez, volver atrás tras cerrar
  sesión, recargar tras confirmar, ocho pedidos simultáneos sobre un producto con tres unidades (3 sincronizados y 5 descartados,
  sin stock negativo) e inyección (XSS, SQL, 6000 caracteres y unicode) en 13 pantallas. Salieron **EXP-01** y **EXP-02**
  (ver el registro de defectos), corregidos el mismo día.
- **Flujo manual:** secciones 1, 1b, 2.1, 2.4, 6b, 6c, 7, 7b, 8, 10 (remito, liquidación de un mes cerrado, eliminar), 11
  (devolución a depósito y hora de corte), 12 (validaciones de la API, fecha prometida, indicadores), 13 (los diez motivos,
  validaciones y evidencia de la visita) y 14 (geocodificación y hoja de ruta por distancia). Ningún defecto más.
- **Sigue sin ejecutar:** la alta de stock y de recepciones por pantalla (2.2 y 2.3), los puntos de picking del comercio (3), peso y
  capacidad del vehículo (10.1 y 10.2), el mapa y el horario estimado desde el celular (10.4 y 12.5), la segunda visita
  fallida, y apagar el broker de verdad para la cola de mensajes muertos (hay prueba manual del 08/11, punto 9).
- **IA:** el gateway se probó con un servidor HTTP propio (respuesta válida, inválida, caído y lento) y en vivo con un proveedor
  falso; **no se probó una respuesta real de Claude**: el 26/11/2026 se probó contra la API real, pero sin saldo en la cuenta, así que solo se verificó el fallback (ver [PRUEBAS-DE-IA.md](PRUEBAS-DE-IA.md)).
