# Declaración de uso de inteligencia artificial

La consigna (Sección 9) permite usar IA generativa como asistente y pide
declarar qué se usó y para qué en cada entrega obligatoria.

> **Estado:** la declaración general del equipo está escrita y verificada contra el repositorio. **Falta la declaración de cada integrante** (tabla de
> la sección «Declaración por integrante»): cada uno escribe lo suyo, con honestidad. Una afirmación de la IA sin test ejecutado ni
> evidencia se toma como NO VERIFICABLE.

## Declaración general del equipo

El equipo del Grupo 9 (Felipe Forte, Florencia Ayala, Facundo Larghero y Juan Aragón) declara que usó inteligencia artificial generativa
como **asistente** durante toda la cursada y en todo el desarrollo de Rabbit: desde el diseño hasta las pruebas y la documentación.
Esta declaración cuenta cómo la usamos, para qué y con qué límites. La IA aceleró el trabajo; **las decisiones, la revisión y la
responsabilidad por el resultado son del equipo**.

### Qué herramienta y cuánta presencia

La herramienta principal fue **Claude Code (Anthropic)**. La presencia es visible y verificable en el historial público del repositorio
(29/11/2026): de 309 commits, 247 llevan el trailer `Co-Authored-By` de Claude y 35 tienen a Claude como autor. No la ocultamos: figura
commit por commit.

### Para qué la usamos, por etapas

| Etapa | Cómo ayudó la IA | Qué quedó del lado del equipo |
|---|---|---|
| Diseño y arquitectura | Proponer alternativas y señalar sus costos | Elegir. Cada decisión está en un ADR con contexto, alternativas descartadas y consecuencias (73 ADR en [DECISIONES.md](../arquitectura/DECISIONES.md)) |
| Implementación | Escribir componentes, API REST, integración SOAP, mensajería y vistas | Revisar cada cambio y poder explicarlo |
| Pruebas | Generar tests unitarios, de integración, de contrato, de punta a punta y de carga | Decidir qué se prueba, leer los resultados y tomar los fallos como defectos reales |
| Seguridad | Revisar el código con criterio defensivo y proponer correcciones | Verificar con herramientas (ZAP, gitleaks, OSV) y registrar lo que no se pudo verificar |
| Documentación | Redactar y ordenar la documentación funcional, técnica y de testing | Contrastar cada número y cada afirmación con el código y el CI |

### Cómo nos aseguramos de entender lo que aplicamos

1. **Cada cambio se revisa y se mide.** Pasa por el CI, que exige tests, cobertura de la capa de negocio (≥ 80 % de líneas y ≥ 70 % de ramas),
   mutación (PIT ≥ 60 %), análisis estático y seguridad; y un workflow aparte (Estabilidad) repite la suite 3 veces para detectar pruebas
   inestables. Si algo falla, se corrige antes de dar el cambio por bueno.
2. **La IA propone y el equipo decide.** Cuando la IA se equivocó, las mediciones lo mostraron y se corrigió (ver «Casos en que la IA se
   equivocó»). Las decisiones de diseño tienen su ADR, que es donde se explica el porqué.
3. **Una afirmación de la IA sin test ejecutado ni evidencia se toma como NO VERIFICABLE**, como piden los criterios de la cátedra. Lo que no
   pudimos comprobar lo escribimos como tal: la respuesta real del modelo de IA del producto, la rotación de las contraseñas del incidente del
   27/10 y varias pruebas manuales.
4. **Cada integrante tiene que poder defender su parte**: qué hace el código, por qué se eligió esa solución frente a las alternativas, cómo
   se prueba y qué pasa si falla. Si no se puede explicar, no cuenta como hecho.
5. **Usamos la IA para entender, no para saltear el entendimiento.** Pedirle una explicación, una alternativa o una revisión es válido; copiar un resultado
   que no se entiende, no.

### Contenidos de la cursada que se aplicaron y que cada integrante debe poder explicar

| Contenido | Dónde está aplicado | Qué se tiene que poder explicar |
|---|---|---|
| Arquitectura en capas y componentes | [ARQUITECTURA.md](../arquitectura/ARQUITECTURA.md): presentación, negocio y datos | Por qué la vista no ve entidades JPA y dónde viven las reglas |
| Patrón State | `Confirmado`, `EnCamino`, `Cancelado` y el resto de los estados del pedido (`pedidos/datos/model`) | Cómo una transición inválida llega a un 409 (`TransicionesInvalidasDevuelven409Test`) |
| Transacciones y consistencia | [TRANSACCIONES.md](../arquitectura/TRANSACCIONES.md) y ADR-063 (bandeja de salida) | Por qué el aviso se guarda en la misma transacción que el cambio de estado |
| Mensajería y resiliencia | Cola y tópico JMS, DLQ (ADR-064), circuito del banco (`CircuitBreakerBanco`) | Qué pasa si el broker o el banco se caen, y cómo se recupera el sistema |
| Integración SOAP | `BancoClient` y el banco legado simulado | Cómo se traduce un Fault de negocio y por qué se rechazan las entidades externas (XXE) |
| API REST | `Idempotency-Key`, ETag con 412, Problem Details (`ApiRestIT`) | Qué garantiza cada cabecera y qué código devuelve cada error |
| Seguridad | [INFORME-SEGURIDAD.md](../seguridad/INFORME-SEGURIDAD.md) (OWASP ASVS y API Top 10) | Qué es BOLA, por qué no usamos JWT (ADR-067) y cómo se limita la fuerza bruta |
| Testing y calidad | [Plan de pruebas](../testing/PLAN-DE-PRUEBAS.md) y [informe de ejecución](../testing/INFORME-DE-EJECUCION.md) | Qué mide la cobertura, qué agrega la mutación y por qué una prueba inestable es un problema |
| IA dentro del producto | `integracion.ia` (ADR-066 y 073) | Por qué la salida del modelo se valida contra una lista cerrada y qué pasa si el proveedor no responde |

### Lo que no hicimos ni afirmamos

- No afirmamos haber probado el etiquetado con una respuesta real del modelo (falta saldo en la cuenta): ver [PRUEBAS-DE-IA.md](../testing/PRUEBAS-DE-IA.md).
- No damos por rotadas las contraseñas del incidente de seguridad del 27/10/2026: solo comprobamos que ya no están en el repositorio.
- Cada integrante completa abajo su declaración individual. Mientras no lo haga, figura como pendiente.

## Declaración por integrante

| Integrante | Herramientas de IA usadas | Para qué | Qué validó a mano | Qué descartó o corrigió | Estado |
|---|---|---|---|---|---|
| Felipe Forte (QA) | Claude Code (Anthropic, modelo Claude Sonnet 5.5) | Implementación y revisión de código, tests, documentación de testing, lectura de los resultados del CI y de SonarCloud (ver el detalle abajo) | Cada número del informe de ejecución contra la corrida real del CI y la API de SonarCloud; el escaneo de secretos; el estado del Trello | Ver «Casos en que la IA se equivocó» | Escrita; el integrante la confirma |
| Florencia Ayala | *(completar)* | *(completar)* | *(completar)* | *(completar)* | ⏳ Pendiente |
| Facundo Larghero | *(completar)* | *(completar)* | *(completar)* | *(completar)* | ⏳ Pendiente |
| Juan Aragón | *(completar)* | *(completar)* | *(completar)* | *(completar)* | ⏳ Pendiente |

**Qué dice el historial de Git** (29/11/2026): 309 commits en total; 247 llevan el trailer `Co-Authored-By` de Claude y 35 tienen a
Claude como autor. Todo test generado con IA lo revisó y lo firmó (autor en Git) un integrante, que tiene que poder explicarlo.

## IA usada para testear (declaración, Eje E, 8.1)

| Herramienta | Versión | Para qué se usó | Qué se aceptó | Qué se corrigió o descartó |
|---|---|---|---|---|
| Claude Code (Anthropic) | Claude Sonnet 5.5 | Escribir tests unitarios y de integración (JUnit 5, REST Assured), pruebas de contrato y punta a punta, revisión defensiva del código, diagnóstico de fallas del CI, armado de los documentos de testing | Tests y correcciones que pasaron en el CI y se revisaron en el diff | Ver «Casos en que la IA se equivocó» |
| gitleaks, ZAP, Trivy, OSV-Scanner, CodeQL, SonarCloud | Las del CI | Análisis automático (no son IA generativa; se listan porque su resultado se interpretó con ayuda de IA) | Los resultados del CI, sin cambiarlos | Las alertas de ZAP se justificaron una por una (ver el [informe de seguridad](../seguridad/INFORME-SEGURIDAD.md)) |

**Prompts representativos** (transcriptos de la sesión del 29/11/2026):

1. *«corre un test para confirmar la rotación de las claves expuestas»*. Salida aceptada: escaneo de gitleaks sobre el historial completo
   (287 commits) y los archivos actuales, y comprobación de que la consola de WildFly pide credenciales. **Lo que se descartó:** probar las
   contraseñas viejas contra la base compartida, porque el propio equipo desactivó esa verificación a propósito; por eso la rotación quedó
   como **no comprobada** en el informe.
2. *«intenta dejar el pdf lo mas completo posible»*. Salida aceptada: el resumen de cumplimiento, la evidencia gráfica y el PDF único.

## Casos en que la IA se equivocó y se detectó

- **Conteo de defectos.** Al preparar el Trello, la IA dijo que quedaban 25 defectos sin tarjeta. Al cruzarlo con el registro eran **26**
  (30 defectos menos los 4 que ya tenían tarjeta). Se detectó contando las filas del registro y se corrigió antes de crear las tarjetas.
- **Un informe que decía 0 issues Blocker.** El informe de ejecución afirmaba que SonarCloud no tenía issues Blocker. Al leer la API de
  SonarCloud había uno (SON-08, un *code smell*): se corrigió y quedó registrado como defecto.
- **Una prueba que falló en local y no en el CI.** `DatosPersonalesTest.unTextoLargoSinArrobaSeProcesaAlInstante` falló dos veces en la
  máquina cargada. No se dio por buena ni por rota: se corrió sola (3 de 3), se miró el CI y se dejó escrito que es sensible a la carga.
  **No se pudo repetir con la máquina en reposo**, así que es una interpretación, no una confirmación.

## IA por usar (plan, Eje E, 8.2) — propuesta, el equipo la confirma

| Qué | Objetivo medible | Riesgo que se controla |
|---|---|---|
| Generar casos de prueba borrador a partir de cada criterio de aceptación | Cubrir los 130 criterios y subir los casos negativos o de borde por encima del 44 % actual | Que sean casos triviales: cada caso se revisa y se firma, y solo cuenta si hay test ejecutado |
| Triage de defectos: sugerir severidad y causa raíz al registrarlos | Registrar cada defecto el mismo día en que aparece | Que la severidad sea optimista: la confirma el QA |
| Mutación y revisión: pedir tests que maten los mutantes que sobreviven | Subir el mutation score por encima del 88,5 % | Tests que mockean la clase bajo prueba o con aserciones triviales (se anulan según los criterios) |
| Pruebas visuales automáticas de las pantallas | Detectar regresiones de la interfaz entre versiones | Falsos positivos por cambios de contenido |


## IA dentro del producto (funcionalidad)

Rabbit tiene un gateway propio (`com.rabbit.integracion.ia`, ADR-073) que desacopla al negocio del proveedor (API de Claude):

- **Instrucciones de entrega:** el texto libre de quien recibe se convierte en indicaciones fijas para el repartidor
  (por ejemplo "Llamar antes", "Dejar en portería").
- **Comentarios de calificaciones:** se clasifican por sentimiento y tema para los indicadores.

Controles: timeout de 5 s, fallback sin IA (sin clave o ante error el flujo sigue y se muestra el texto original), entrada validada,
salida validada contra una lista cerrada y sin datos personales hacia el proveedor. Pruebas: ver
[PRUEBAS-DE-IA.md](../testing/PRUEBAS-DE-IA.md).

**Límite de lo probado:** se verificaron la validación y el comportamiento ante fallas (con un proveedor falso y, el 26/11/2026,
contra la API real en modo fallback). **No se probó el etiquetado con una respuesta real del modelo**, por falta de saldo en la
cuenta de Anthropic.

## IA como asistente de desarrollo

- **Claude Code (Anthropic)**: Implementación asistida de componentes (Pagos, Repartidores, Notificaciones, tópico JMS, integración SOAP con el banco, API REST, circuit breaker, vistas por tipo de usuario y ruteo), revisión de seguridad y sus correcciones, optimización de consultas (N+1), robustez (pool de conexiones, integridad al eliminar comercios), desafíos opcionales (prueba de escalabilidad y su script, banco legado en Node.js), componente Transportistas (adaptadores REST y SOAP, simuladores y seguimiento), ruteo por zona (zonas por código postal y despacho automático), organización de las vistas por tipo de usuario, link al recorrido en el mapa, revisión de la API REST contra la Clase 10 y sus correcciones (versión `/v1`, idempotencia, Problem Details, Bean Validation, cancelación, HATEOAS, seguimiento por código, ERP atado a su comercio y contrato OpenAPI), cotización con transportistas, HTTPS obligatorio, código de seguimiento en el portal del comercio, página pública de seguimiento, mejoras visuales (tablas como tarjetas en el celular, encabezado compacto, resumen de pedidos), revisiones de código y sus correcciones, deuda técnica (webhook de transportistas, después retirado por ADR-029; transportista moderno en Python, avisos por mail, contraseñas solo en el realm y límite de intentos de login, plan B en el despacho por zona), tests automatizados (JUnit 5 y REST Assured), mejoras del tablero de Trello (peso y capacidad, remito, liquidación mensual, mapa en vivo, cuentas compartidas, eliminación por el administrador) y sus correcciones (lista de espera, hora de corte, devolución al depósito, hoja de ruta recomendada, propuesta de cobro por almacenamiento), mejoras frente a los líderes de última milla (datos y avisos por mail a quien recibe, visitas fallidas con evidencia y devolución al comercio, fecha prometida, franja horaria en el seguimiento, indicadores con gráficos y CSV, hoja de ruta con OpenStreetMap, mails reales por SMTP, hora de corte a las 07:00, email obligatorio, no cancelar lo que salió a reparto, editar y eliminar stock), revisión responsive, pruebas funcionales sobre la app desplegada, redacción de la documentación técnica, del manual de usuario, de la documentación funcional y del dossier de contexto verificado contra el código, con sus diagramas (`docs/entrega/`, retirado después del repositorio)

Todo el código generado con asistencia fue revisado por el equipo, y
cada integrante tiene que poder explicarlo y defenderlo en la instancia
oral.
