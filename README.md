# Rabbit — Qué se pide para el lunes y dónde estamos

**Entrega y presentación: lunes 30/11/2026.** Estado al domingo 29/11/2026 por la noche. Las pruebas corrieron sobre `029594d`; `main` y el tag `v1.0-final` están en `451e1f3`, que solo suma documentación y el script del PDF.
Leyenda: ✅ listo y verificado · ⚠️ listo con una salvedad que hay que saber decir · ⏳ falta, y lo tiene que hacer una persona del equipo.

## En una frase
Todo lo técnico está terminado y medido, y lo de gestión también: tag final, ensayo de la demo y del desafío de heterogeneidad, base de Docker limpia, seguimiento en Trello (no se usa Jira; el QA es Felipe Forte), registro de defectos con sus enlaces, diagramas con bandeja de salida y DLQ, y **una declaración de uso de IA única para todo el grupo**. El CI, Seguridad, Carga, CodeQL y Estabilidad dieron verde con 42 pruebas de punta a punta. **Lo que falta** es registrar la fecha y el responsable de la rotación de las claves expuestas, confirmar que el Grupo es el 9, y los 28 casos con pasos manuales sin ejecutar.

## 1. Lo que pide la consigna, punto por punto

### Integraciones y producto
| Se pide | Estado | Dónde mirarlo |
|---|---|---|
| Integración SOAP legado con Fault y protección XXE | ✅ XXE rechazado con Fault; el banco rechaza importes menores o iguales a cero | `docs/seguridad/INFORME-SEGURIDAD.md` |
| API REST con Idempotency-Key, ETag y Problem Details | ✅ Newman: 50 requests, 71 aserciones, 0 fallas | `docs/testing/` |
| Mensajería con cola, tópico y DLQ | ✅ implementada y probada | `docs/arquitectura/DECISIONES.md` |
| Banco y transportistas simulados | ✅ probados en vivo: el banco rechaza importes ≤0 y >$500.000 con Fault; el transportista REST cotiza, rechaza >50 bultos y cancela. Se corrigió que la cotización sumara recargo con `cobrarAlEntregar: false` |
| Resiliencia: timeout de 5 s y fallback | ✅ circuit breaker del banco y corte del broker probados con un broker real (`scripts/testing/resiliencia-broker.sh`, también en el CI); **igual hay que mostrarlo en vivo** (ver G6) | ADR y `INFORME-DE-EJECUCION.md` |
| IA a través de un gateway propio | ⚠️ gateway con validación, timeout y fallback, todo probado. **La respuesta real del modelo no se verificó** (cuenta sin crédito) | `docs/consigna/USO-DE-IA.md`, `docs/testing/PRUEBAS-DE-IA.md` |
| QA designado | ✅ Felipe Forte. El seguimiento está en Trello (no se usa Jira) | Trello |

### Umbrales de calidad (Ejes A–E)
| Se pide | Umbral | Resultado real | Estado |
|---|---|---|---|
| Cobertura del código de negocio | ≥80 % líneas, ≥70 % ramas | 98,2 % y 92,1 % | ✅ |
| Mutación (PIT) | ≥60 % | 88,5 % | ✅ |
| SonarCloud | Quality Gate aprobado | Aprobado, 0 bugs, 0 vulnerabilidades, 0 Blocker | ✅ |
| Rendimiento (k6) | p95 < 500 ms | p95 73 ms, 16.264 requests, 0 % de errores | ✅ |
| Seguridad (ZAP) | Sin alertas High | 0 High en baseline y en API; las advertencias están justificadas | ✅ |
| Accesibilidad (Lighthouse) | ≥90 | 100 en las 9 pantallas medidas | ✅ |
| Defectos abiertos | Sin Blocker/Critical, hasta 3 Major con workaround | 0 abiertos (31 registrados, todos cerrados) | ✅ |
| Documentación completa | Plan de pruebas, trazabilidad, defectos, manual | Hecha y reunida en un PDF único; QA: Felipe Forte. El manual de usuario se entrega aparte del repo y se probó con 6 tareas (`MAN-1` a `6`) | ✅ |
| Defensa individual | Cada integrante explica su parte | Depende de cada uno | ⏳ |

### Ensayo de entrega G1–G8
| Código | Se pide | Estado |
|---|---|---|
| G1 | Build reproducible con un solo comando | ✅ verificado en CI (job del `.env`) |
| G2 | Tag `v1.0-final` en `main` | ✅ en `451e1f3` (anotado y publicado). Las pruebas corrieron sobre `029594d`; los commits posteriores solo cambian documentación y el script del PDF, y también pasaron en verde. Si se publica algo más en `main`, el tag queda un commit atrás |
| G3 | CI en verde | ✅ ver nota abajo |
| G4 | Seguimiento al día y QA designado | ✅ Trello al día (confirmado por Felipe) y QA: Felipe Forte |
| G5 | Sin secretos en el historial | ✅ gitleaks en CI |
| G6 | Demo en vivo | ✅ ensayo realizado (confirmado por Felipe el 29/11). Igual hay que poder explicar cada punto de la sección 3 |
| G7 | Declaración de uso de IA | ✅ una sola declaración para todo el grupo, en `docs/consigna/USO-DE-IA.md` y en el PDF de testing |
| G8 | Informe honesto | ✅ los 31 defectos de `docs/testing/REGISTRO-DE-DEFECTOS.md` tienen su enlace corto de Trello (una tarjeta por defecto, etiqueta *Defecto*; RES-01 y RES-02 comparten la tarjeta SEC-11), publicado en `main`. El 29/11 se encontró y cerró SON-08 (un Blocker de SonarCloud) |

**Nota sobre el CI:** sobre `029594d` pasó todo en verde: CI (los 8 jobs, con Mutación y SonarCloud, en 6 min 25 s), Seguridad, Carga y CodeQL; y el workflow **Estabilidad** (3 vueltas seguidas del CI) también, en 16 min 48 s. El CI ahora corre además las pruebas del 29/11 (E2E-12 a 14, SEG-7 a 9, MAN-1 a 6 y el script del broker). Dos veces un job falló por algo ajeno al código: el 23/11 Chrome no levantó en el runner (Lighthouse) y el 29/11 Maven Central devolvió un error 429 al bajar el driver de PostgreSQL; pasaron al reintentar. Si pasa de nuevo, reintenten el job (`Re-run failed jobs` en GitHub) y no toquen nada. Se decidió no cambiar el Dockerfile para no sumar riesgo.

## 1b. Qué significa cada prueba y cómo responde a lo que se pide
Cada fila es un tipo de prueba que corre en GitHub Actions (la primera también se corrió en local). **Resultado** son las cifras de la corrida sobre `029594d` (29/11/2026), leídas de los logs del CI y de la API de SonarCloud. Detalle en `docs/testing/INFORME-DE-EJECUCION.md`.

### Pruebas funcionales (¿el sistema hace lo que debe?)
| Prueba | Qué es | Resultado | Qué parte de lo pedido cubre |
|---|---|---|---|
| **Unitarias** (`mvn test`, JUnit) | Prueban una clase aislada, sin base ni red: reglas de negocio, estados del pedido, validaciones, beans de las pantallas | **1.281 tests, 0 fallas, 0 omitidos** (en local y en CI) | Lógica de negocio y patrones (State, 409 ante transición inválida); es la base del umbral de cobertura |
| **Integración `*IT`** (`mvn verify -Pintegracion`) | Levantan WildFly, PostgreSQL y el broker en Docker y pegan contra la API real | **51 tests, 0 fallas** (`ApiRestIT` 24, `SeguridadIT` 20, `MejorasUltimaMillaIT` 7) | API REST (Idempotency-Key, ETag, Problem Details), autenticación y roles, mensajería |
| **Newman** (Postman) | Recorre la colección de la API como lo haría un cliente | **50 requests, 71 aserciones, 0 fallas** | Contrato funcional de la API REST y primer flujo de punta a punta |
| **Contrato** (WSDL y Schemathesis) | Verifica que lo implementado coincida con lo documentado: el WSDL del SOAP y el OpenAPI del REST. Schemathesis genera casos automáticos, incluidos inválidos | WSDL: pasa. OpenAPI: **847 casos generados, 847 pasaron, 6 omitidos** | Integración SOAP y API REST: lo publicado es lo que realmente responde |
| **E2E** (Playwright) | Maneja un navegador real sobre la app desplegada: login, flujos del comercio, operador y repartidor, y desde el 29/11 carga de datos por pantalla e inyección en formularios | **42 pruebas pasaron** (11 flujos, 6 de seguridad, 8 de accesibilidad, 11 de datos e inyección y 6 del manual de usuario) | Que las pantallas JSF funcionan de punta a punta; los beans no los mide Sonar, esto los cubre |
| **Prueba del manual de usuario** (`MAN-1` a `6`) | Sigue 6 tareas del manual usando solo los textos que el manual nombra; si no coinciden con la pantalla, falla | **6 de 6 pasan**; se comprobó que puede fallar | El criterio «el docente ejecuta una tarea del manual» |
| **Resiliencia del broker** (`scripts/testing/resiliencia-broker.sh`) | El tópico rechaza los envíos, se dan de alta pedidos y se restaura | Los pedidos se crean, los avisos quedan pendientes y salen solos | El criterio «se apaga el broker y no se pierden mensajes» |

### Pruebas de calidad del código (¿están bien probadas las pruebas?)
| Prueba | Qué es | Umbral | Resultado | Estado |
|---|---|---|---|---|
| **Cobertura** (JaCoCo) | Qué porcentaje de las líneas y ramas del código de negocio ejecutan los tests | ≥80 % líneas, ≥70 % ramas | **98,2 % y 92,1 %** | ✅ |
| **Mutación** (PIT) | Cambia el código a propósito (un `>` por `>=`) y mira si algún test lo detecta. Mide si los tests sirven, no solo si pasan por la línea | ≥60 % | **88,5 %** (2.526 de 2.853 mutantes detectados) | ✅ |
| **SonarCloud** | Análisis estático: bugs, vulnerabilidades, duplicación, code smells y cobertura del código nuevo | Quality Gate aprobado | **Aprobado**, 0 bugs, 0 vulnerabilidades, 0 Blocker, 0 Critical | ✅ |

### Pruebas no funcionales (¿lo hace bien, rápido y seguro?)
| Prueba | Qué es | Umbral | Resultado | Estado |
|---|---|---|---|---|
| **Rendimiento** (k6) | Simula usuarios concurrentes durante varios minutos y mide los tiempos | p95 < 500 ms, errores < 1 % | **p95 73 ms, 16.264 requests, 0 % de errores** | ✅ |
| **Accesibilidad** (Lighthouse) | Audita cada pantalla: contraste, etiquetas, roles para lectores de pantalla | ≥90 | **100** en las 9 pantallas medidas | ✅ |
| **Seguridad: ZAP baseline** | Escaneo pasivo de la web: cabeceras, cookies, información expuesta | Sin alertas High | **0 fallas**, 9 advertencias justificadas, 59 reglas pasan | ✅ |
| **Seguridad: ZAP API** | Escaneo activo y autenticado de la API: intenta inyecciones y accesos indebidos | Sin alertas High | **0 fallas**, 1 advertencia justificada, 119 reglas pasan | ✅ |
| **Dependencias** (OSV y Dependency-Check) | Busca librerías con vulnerabilidades conocidas (CVE) | Sin críticas | En verde | ✅ |
| **Imagen Docker** (Trivy) | Busca vulnerabilidades en la imagen que se despliega | Sin críticas | En verde | ✅ |
| **Secretos** (gitleaks) | Busca claves o contraseñas en el código y el historial | Ninguna | En verde (G5) | ✅ |
| **CodeQL** | Análisis estático de seguridad de GitHub sobre el código | Sin alertas nuevas | En verde | ✅ |
| **Estabilidad** | Repite tres veces seguidas todo el CI para detectar pruebas intermitentes (flaky) | Las 3 vueltas en verde | **3 de 3 en verde** sobre `029594d`, con las pruebas nuevas | ✅ |
| **Configuración `.env`** (G1) | Verifica que un `.env` incompleto corta el arranque con un mensaje claro | Pasa | En verde | ✅ |

### Cómo leerlo frente a lo que se pide
- **"Funciona lo que se prometió"** → unitarias, integración, Newman, contrato y E2E. Todas en verde.
- **"Está bien probado"** → cobertura y mutación. Cubrir una línea no alcanza; PIT demuestra que los tests detectan cambios.
- **"Es seguro"** → ZAP, dependencias, Trivy, gitleaks, CodeQL y `SeguridadIT`.
- **"Es usable y rápido"** → Lighthouse y k6.
- **"Es confiable"** → Estabilidad: que no pase solo porque se tuvo suerte una vez.
- **Lo que ninguna prueba automática puede decir:** que la IA con respuesta real del modelo funcione (ver sección 4), y la demo en vivo (G6), que hay que ensayar a mano.

## 2. Lo que falta, con responsable
### 🔴 Críticos
| # | Pendiente | Estado | Quién |
|---|---|---|---|
| 1 | Seguimiento al día (G4) | ✅ hecho | Felipe |
| 2 | Ids en el registro de defectos (G8): 31 enlaces de Trello | ✅ publicado en `main` | Felipe |
| 3 | Declaración de uso de IA (G7) | ✅ una sola para todo el grupo | Equipo |
| 4 | Tag `v1.0-final` en `main` (G2) | ✅ en `451e1f3` | Felipe |

### 🟠 Importantes
| # | Pendiente | Estado | Quién |
|---|---|---|---|
| 5 | Confirmar que el Grupo es el 9 (salió de la colección de Postman). El QA (Felipe Forte) ya figura en `docs/testing/PLAN-DE-PRUEBAS.md` | ⏳ | Equipo |
| 6 | Ensayo en vivo (ver abajo) | ✅ realizado | Todos los que presenten |
| 7 | Ensayo del desafío de heterogeneidad en la rama `desafio-heterogeneidad`. **La rama se mantiene, no se borra** | ✅ realizado | Todos los que presenten |

### 🟡 UX
| # | Pendiente |
|---|---|
| 8 | Mirar `comercio/mis-liquidaciones` y `comercio/mis-indicadores` entrando como `demo.comercio` |
| 9 | Mirar desde un celular que los montos con `$` no se partan y que los gráficos se vean con datos |

### 🟢 Menores
| # | Pendiente |
|---|---|
| 10 | Base de Docker limpia: reiniciada el 29/11 (0 pedidos y los 7 usuarios de la semilla). **Repetirla justo antes de presentar si se la usó para ensayar** (comando en la sección 5) |

### Estado del Trello (29/11)
Tablero: <https://trello.com/b/9RM3cIkR/rabbit>. To do: 1 (la rotación de las claves expuestas). Pendiente Testing: 1 (días gratis y recargo por stock antiguo: falta que el equipo confirme 7 días, 120 días y 50 %). Testing OK: 81, de las cuales 27 son tarjetas de defectos con la etiqueta *Defecto*. SECs: 11. Lista nueva **«Casos de prueba (QA)»**: 37 tarjetas (una por historia) con el checklist de sus 130 casos; 102 tildados (automatizados y pasan) y 28 sin tildar (pasos manuales pendientes).

**Rotación de las claves expuestas (verificación del 29/11):** gitleaks con las reglas propias no encuentra secretos en el historial de todas las ramas (287 commits) ni en los archivos actuales, y la consola de management de WildFly responde 401 sin credenciales y con las de por defecto. Lo que **no** se pudo comprobar es que las contraseñas viejas estén rotadas en Supabase y en cada WildFly: eso exigiría probarlas contra la base compartida. Falta registrar la fecha y el responsable de cada rotación en `docs/seguridad/INCIDENTE-2026-10-27-SECRETOS-EN-HISTORIAL.md`.

## 3. Ensayo de la demo en vivo (G6)
Hay que mostrar y poder explicar cada una de estas cuatro cosas:
1. **Circuit breaker:** con el banco simulado caído, hacer 4 confirmaciones de pago y ver el fallback y el log `[Pagos][Circuito]`.
2. **Mensajería:** cola, tópico y DLQ, también con el broker apagado.
3. **Mail real:** necesita hotspot del celular. El wifi de la facultad bloquea SMTP.
4. **Repartidor:** pantalla "Mis entregas".

### Desafío de heterogeneidad (opcional, en su propia rama)
`DESAFIOS-OPCIONALES.md` en `main` dice "Cumple, en la rama `desafio-heterogeneidad`" y linkea a ella: **por eso la rama no se puede borrar**. Reimplementa dos sistemas externos en otras tecnologías (ADR-030) y Rabbit los consume sin cambiar su código:
- el banco legado en **Node.js** (`banco-legado/`), por SOAP;
- el transportista moderno en **Python** (`transportista-moderno/`), por REST.

La rama está al día con `main`, sus tests unitarios pasan y el ensayo con el banco en Node y el transportista en Python **ya se realizó** (confirmado por Felipe el 29/11). Alcanza con repetirlo una vez si se quiere mostrar en la defensa.

Entrar a `https://localhost:8443/Rabbit`. El navegador avisa del certificado: es autofirmado, hay que aceptarlo. Cada vez que se reconstruye WildFly el certificado cambia y se pierde la sesión.

## 4. Qué decir con honestidad en la defensa
- **La IA con respuesta real del modelo no se verificó.** La cuenta de Anthropic no tiene crédito. Está probado que la validación de entrada y salida funciona y que, si la IA falla, se muestra el texto original (fallback). No se probó una etiqueta devuelta por el modelo de verdad. Está dicho así en `USO-DE-IA.md` y en `PRUEBAS-DE-IA.md`. No afirmen lo contrario.
- El caso IA-12 (descartar respuesta vieja) está probado a nivel de la consulta, no con una carrera real entre dos hilos.
- **Cobertura total de Sonar: 71,5 %.** El umbral exigido es sobre el código de negocio (98,2 %) y sobre el código nuevo (93,8 %), y ambos se cumplen. Lo que sigue bajo son las pantallas (beans JSF), que se prueban de punta a punta con Playwright pero Sonar no cuenta esa cobertura.
- Sonar marca 224 observaciones de mantenimiento (code smells): ninguna bloquea el Quality Gate. Hubo un Blocker de ese tipo (SON-08, en `ProveedorClaude`) que se corrigió y se confirmó el 29/11.
- **Quedan 28 casos con pasos manuales sin ejecutar** (asignación por capacidad en pantalla, mapa y horario desde el celular, segunda visita fallida), y la rotación de las claves expuestas se comprobó solo en parte: ya no están en el repositorio, pero no se pudo probar que las contraseñas viejas estén cambiadas.
- **El PDF de testing** está en el Escritorio de Felipe (`Clase15_Grupo9_Logistica_Testing.pdf`) y se regenera con `python3 scripts/testing/armar_pdf.py` desde `main`.

## 5. Reglas hasta el lunes
- **No hagan push a `main` sin avisar al equipo.** Cualquier cambio nuevo obliga a esperar de nuevo el CI completo y deja el tag `v1.0-final` un commit atrás.
- **No ensucien la base de Docker** antes de la demo, o resetéenla después con:
  `env -u ANTHROPIC_API_KEY docker compose down -v && env -u ANTHROPIC_API_KEY docker compose up --build -d`
  El `env -u` es obligatorio: si el shell tiene una `ANTHROPIC_API_KEY` propia, pisa la del `.env`.
- No pongan claves ni contraseñas en el repo, en chats ni en capturas.
- Si algo falla en la demo, decirlo y mostrar el fallback es mejor que improvisar.
- Cada integrante tiene que poder explicar su parte en la defensa individual.
