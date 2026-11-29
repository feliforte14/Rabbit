# Cumplimiento de los criterios de testing

Resumen para el QA y para quien evalúa: qué pide cada criterio de los *Criterios de Testing y Aseguramiento de Calidad* (Clase 15),
qué hay hecho y dónde está la evidencia. Versión probada: `v1.0-final` (commit `e57a623`, 29/11/2026). Leyenda:
✅ cumple, con evidencia · ⚠️ cumple con una salvedad que hay que saber decir · ⏳ falta, y lo tiene que hacer una persona del equipo.

**Equipo (Grupo 9):** Felipe Forte (QA responsable), Florencia Ayala, Facundo Larghero y Juan Aragón. Cualquier integrante puede ser
interrogado sobre cualquier test, defecto o herramienta.

## 1. Condiciones de admisibilidad (G1 a G9)

| Cód. | Condición | Estado | Evidencia y salvedades |
|---|---|---|---|
| G1 | Build reproducible desde cero con un único comando, en 15 minutos o menos | ✅ | `docker compose up --build` (README). El CI lo ejecuta de cero en el job «Compose, integración y Newman» (2 min 52 s) y el job «Configuración del .env (G1)» comprueba que un `.env` incompleto corta el arranque con un mensaje claro |
| G2 | Etiqueta de release creada antes de la prueba | ✅ | `v1.0-testing` (10/11/2026) y `v1.0-final` (29/11/2026, commit `e57a623`) |
| G3 | CI en verde sobre la etiqueta | ✅ | Sobre `e57a623`: CI (8 min 26 s), Seguridad, Carga y CodeQL en verde, y Estabilidad con las 3 vueltas en verde. Enlaces en el [informe de ejecución](INFORME-DE-EJECUCION.md) |
| G4 | Plan, matriz, informe de ejecución y registro de defectos entregados | ✅ | Este documento reúne los 8 entregables |
| G5 | Seguimiento actualizado, con estado real y responsable | ⚠️ | El equipo usa **Trello** (la cátedra lo aceptó en lugar de Jira): una tarjeta por defecto (31, etiqueta *Defecto*) y las funcionalidades con su estado y responsable. Los **casos de prueba** no están uno por uno en Trello: viven en la [especificación de casos](ESPECIFICACION-DE-CASOS.md) |
| G6 | Sin secretos en el historial | ✅ | gitleaks con reglas propias sobre los 287 commits de todas las ramas y los archivos actuales: sin hallazgos (29/11/2026). El incidente del 27/10/2026 (dos contraseñas) se resolvió con reescritura del historial. **No se pudo comprobar la rotación de las contraseñas viejas** ni se registró su fecha y responsable: ver el [incidente](../seguridad/INCIDENTE-2026-10-27-SECRETOS-EN-HISTORIAL.md) |
| G7 | Demo en vivo del flujo principal | ✅ | El equipo ensayó la demo y el desafío de heterogeneidad (confirmado el 29/11/2026). Guion en [FLUJO-DE-PRUEBAS.md](../pruebas/FLUJO-DE-PRUEBAS.md) |
| G8 | Declaración de uso de IA completa | ⏳ | Falta la declaración de cada integrante: ver [USO-DE-IA.md](../consigna/USO-DE-IA.md) |
| G9 | Honestidad del informe | ✅ | Ningún defecto conocido omitido. El 29/11/2026 se encontró y registró **SON-08** (un Blocker de SonarCloud que el informe anterior no mostraba). Los límites están dichos: IA con respuesta real sin probar, pruebas manuales parciales, resiliencia del broker sin prueba automatizada |

## 2. Eje A: historias de usuario y criterios de aceptación (25 %)

| Criterio | Estado | Evidencia y salvedades |
|---|---|---|
| Criterios en formato Dado / Cuando / Entonces | ✅ | 37 historias y 130 criterios en [DOCUMENTACION-FUNCIONAL.md](../funcional/DOCUMENTACION-FUNCIONAL.md) |
| Priorización MoSCoW por historia | ✅ | En la [matriz de trazabilidad](MATRIZ-DE-TRAZABILIDAD.md) |
| Sin huecos en la trazabilidad (toda HU y todo criterio con al menos un caso) | ✅ | 37 historias y 130 casos (CP) en la [matriz](MATRIZ-DE-TRAZABILIDAD.md) y la [especificación](ESPECIFICACION-DE-CASOS.md). Las 66 clases de prueba que cita la matriz se verificaron una por una contra el código |
| Al menos 40 % de casos negativos o de borde | ✅ | 57 de 130 = 44 % (el tipo lo clasificó una regla sobre el texto; el QA la revisa) |
| 100 % de las HU ejecutadas y ≥ 95 % de criterios pasados | ⚠️ | Lo automatizado pasa completo. Las pruebas **manuales** se hicieron en parte (10/11/2026) y no están asignadas historia por historia: [informe de ejecución](INFORME-DE-EJECUCION.md), puntos 6 y 7 |
| Al menos 5 escenarios críticos de punta a punta en el pipeline | ✅ | 11 flujos (E2E-1 a 11) con Playwright en el job «E2E y accesibilidad» |
| Prueba del manual de usuario | ⚠️ | El manual de usuario se entrega aparte del repositorio y no se ejecutó una prueba de «seguirlo sin ayuda» |
| Prueba exploratoria | ✅ | Hecha por el equipo el 10/11/2026 (doble clic, concurrencia, sesión vencida, inyección en 13 pantallas): generó SES-01, EXP-01, EXP-02 y EXP-03 |
| Responsive a 360, 768 y 1280 px; accesibilidad ≥ 90 y sin violaciones críticas | ✅ | axe en 8 pantallas y los tres anchos (WCAG 2.2 AA); Lighthouse 100 en las 9 pantallas medidas |

## 3. Eje B: código y pruebas automatizadas (25 %)

| Criterio | Umbral | Medido | Estado |
|---|---|---|---|
| Cobertura de líneas, capa de negocio | ≥ 80 % | **98,2 %** | ✅ |
| Cobertura de ramas, capa de negocio | ≥ 70 % | **92,1 %** | ✅ |
| Mutation score (PIT) | ≥ 60 % | **88,5 %** (2526 de 2853) | ✅ |
| Quality Gate de SonarCloud | Aprobado; 0 bugs Blocker/Critical; 0 vulnerabilidades; duplicación ≤ 3 %; ratings A; hotspots 100 % | **Aprobado**; 0 bugs; 0 vulnerabilidades; 0,7 %; A / A / A; 100 % | ✅ (con SON-08 pendiente de confirmar: un *code smell* Blocker corregido en el código) |
| Integración con dependencias reales (base y broker en contenedor) | Sin mocks en memoria | 51 pruebas `*IT` contra el sistema real levantado con compose (base PostgreSQL y broker Artemis reales) | ⚠️ Es a través de la API, no con Testcontainers por repositorio; la diferencia con el criterio está declarada en el [plan](PLAN-DE-PRUEBAS.md) |
| Pruebas de API | Colección versionada, corrida en CI, cada endpoint con un caso de éxito y uno de error | Newman: 50 requests y 71 aserciones, 0 fallas | ✅ |
| Pruebas de contrato | Respuestas validadas contra OpenAPI y WSDL | Schemathesis: 847 casos, 847 pasaron; WSDL en el job de contrato | ✅ |
| Patrón State | Toda transición inválida probada y devuelve 409 | `EstadoDelPedidoTest` (17 casos), `TransicionesInvalidasDevuelven409Test` y `ProblemaMapperTest.unaTransicionInvalidaEs409` | ✅ |
| Tiempo total del pipeline | ≤ 15 min | 8 min 26 s (con la mutación incluida) | ✅ |
| Pruebas inestables | 0, con la suite 3 veces seguidas | 0 en las 3 vueltas del workflow Estabilidad (13 min 6 s) | ✅ (con una prueba de tiempo sensible a la carga de la máquina local, descrita en el informe, punto 5) |

## 4. Eje C: integración y resiliencia (20 %)

| Escenario del criterio | Resultado esperado | Evidencia | Estado |
|---|---|---|---|
| SOAP: respuesta válida, Fault de negocio, Fault técnico | Se mapea a la respuesta correcta; el Fault no llega crudo al usuario | `BancoClientTest.unPagoAprobadoDevuelveElCodigoDeAutorizacion`, `elFaultDeNegocioSeTraduceAUnRechazoConElMotivo`, `unRechazoNoCuentaComoFallaDelBanco` | ✅ |
| SOAP o REST externo no responde en 5 s | Timeout, reintento acotado o circuit breaker, sin hilos colgados | `CircuitBreakerBancoTest` (8 casos), `BancoClientTest.unBancoQueNoRespondeDaNoDisponibleYAlTerceroAbreElCircuito`, `PagoServiceTest.siElBancoNoRespondeElPedidoNoSeConfirma`, `TransportistaServiceTest.siElTransportistaNoRespondeNoSeDeriva`; demo en vivo (3 fallas lentas y la cuarta al instante) | ✅ |
| Se apaga el broker durante la demo y vuelve | No se pierden mensajes; se recupera solo | Bandeja de salida (ADR-063): `EnvioDeEstadosPendientesTest.conElBrokerCaidoTodoQuedaPendienteYNoSePropagaLaExcepcion` y prueba manual con Docker del 08/11/2026 | ⚠️ Sin prueba **automatizada** con un broker real; se muestra en vivo |
| Mensaje duplicado | Se procesa una sola vez | `PedidoServiceTest.noSeSincronizaDosVecesNiUnoQueNoExiste` | ✅ |
| Mensaje inválido o que falla N veces | Va a la cola de mensajes muertos (DLQ), con registro y reproceso | ADR-064: 5 intentos y `jms.queue.DLQ`; `NotificacionesServiciosTest.siNoSePuedeLeerElTextoVaALaDLQ`; `scripts/dlq.sh` para listar, reprocesar o descartar | ✅ |
| Falla a mitad de una operación transaccional | Rollback completo; outbox o compensación documentada | [TRANSACCIONES.md](../arquitectura/TRANSACCIONES.md) y ADR-063 (el aviso se guarda en la misma transacción) | ✅ |
| REST: POST repetido con la misma `Idempotency-Key` | Un único recurso; misma respuesta | `ApiRestIT.unReintentoConLaMismaClaveNoDuplica` y `laMismaClaveConOtroPedidoEs422` | ✅ |
| REST: actualización concurrente con ETag desactualizado | 412 | `ApiRestIT.cancelarConUnETagDesactualizadoEs412` | ✅ |
| REST: errores | Problem Details (RFC 9457) y códigos 400/401/403/404/409/422/429/5xx | `ApiRestIT` (400, 401, 403, 404, 422), `TransicionesInvalidasDevuelven409Test` (409), `SeguridadIT.laFuerzaBrutaContraLaApiTerminaEn429` (429) y `unCuerpoMalFormadoEs400SinDetallesInternos` (errores sin detalles internos) | ✅ |
| Carga: 50 usuarios concurrentes, 5 minutos | p95 < 500 ms y errores < 1 % | k6: p95 73 ms, 16264 requests, 0,00 % de errores | ✅ |

## 5. Eje D: seguridad (20 %)

La matriz completa, con el estado CUMPLE / NO CUMPLE / NO VERIFICABLE / NO APLICA de cada prueba, está en el
[informe de seguridad](../seguridad/INFORME-SEGURIDAD.md). Resumen de la corrida del 29/11/2026: ZAP baseline y ZAP API con **0 alertas
High y 0 fallas** (las advertencias están justificadas una por una), OSV-Scanner sin vulnerabilidades, Trivy y gitleaks en verde, y
escaneo del historial completo sin hallazgos. Dos límites: los formularios JSF no tienen prueba automatizada de inyección (NO
VERIFICABLE) y la rotación de las contraseñas del incidente no se pudo comprobar.

## 6. Eje E: inteligencia artificial (10 %)

| Criterio | Estado | Evidencia y salvedades |
|---|---|---|
| Declaración de la IA usada para testear | ⏳ | [USO-DE-IA.md](../consigna/USO-DE-IA.md): la parte común está escrita; **falta la declaración de cada integrante** |
| Plan de IA por usar | ⚠️ | Escrito como propuesta; el equipo tiene que confirmarlo |
| Pruebas de la funcionalidad de IA del sistema | ⚠️ | 16 casos en [PRUEBAS-DE-IA.md](PRUEBAS-DE-IA.md): validación, inyección de prompt, fallback y timeout, probados con un proveedor falso y, el 26/11/2026, contra la API real en modo fallback. **El etiquetado con una respuesta real del modelo no se probó** (la cuenta no tiene saldo) |

## 7. Defectos (sección 9 de los criterios)

31 defectos registrados, todos cerrados o corregidos; **0 abiertos**, 0 Bloqueantes o Críticos abiertos y 0 Mayores abiertos. Uno (SON-08) está
corregido en el código y a la espera de que SonarCloud lo confirme. Detalle en el [registro de defectos](REGISTRO-DE-DEFECTOS.md).

## 8. Lo que falta, dicho sin adornos

1. La declaración de uso de IA de cada integrante (G8).
2. Confirmar en SonarCloud que SON-08 desapareció, con el próximo análisis de `main`.
3. Registrar la fecha y el responsable de la rotación de las claves expuestas.
4. Pruebas manuales que siguen sin ejecutar (lista en el informe de ejecución, punto 7) y una prueba del manual de usuario.
5. Una prueba automatizada del corte del broker con un broker real (hoy se muestra en vivo).
