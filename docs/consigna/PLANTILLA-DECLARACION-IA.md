# Plantilla para la declaración individual de uso de IA

Cada integrante completa **su fila** de la tabla «Declaración por integrante» de [USO-DE-IA.md](USO-DE-IA.md) (son 5 respuestas cortas,
unos 10 minutos). Es una declaración personal: la escribe cada uno, con honestidad, y la puede defender en la instancia oral.
Si algo no se usó, se escribe «no la usé para esto»: eso también es una respuesta válida.

## Las 5 preguntas

1. **¿Qué herramientas de IA usaste?** Nombre y, si la sabés, la versión (por ejemplo: Claude Code, ChatGPT, GitHub Copilot).
2. **¿Para qué las usaste?** Tareas concretas (por ejemplo: «escribir tests de X», «entender cómo funciona el outbox», «revisar mi
   código de Y»), no «ayuda general».
3. **¿Qué validaste a mano?** Lo que comprobaste vos antes de darlo por bueno (correr el test, leer el diff, probarlo en la pantalla).
4. **¿Qué descartaste o corregiste?** Un caso en que la IA propuso algo incorrecto o que no servía, y cómo lo notaste. Los criterios de la
   cátedra valoran mostrar al menos uno.
5. **¿Qué parte podés explicar sin la IA?** Dos o tres cosas de las que hiciste que podrías explicar en voz alta, con tus palabras.

## Qué dice el historial de Git (para ayudarte a acordarte)

El historial es parcial: no incluye lo que hicieron en pareja, ni lo que se subió con otra cuenta. **Corregilo y completalo.**

| Integrante | Commits con su nombre | Qué aparece en el historial |
|---|---|---|
| Florencia Ayala | 4 | Logo, mapa, menú y campos obligatorios en el front (16/10); testing y mejoras con Facundo (17/10); actualización de la documentación (18/10); actualización del BRD (16/11) |
| Facundo Larghero | 5 | Mejoras frente a los líderes de última milla (16/10); indicadores con gráficos y comparación con el período anterior, y descarga en CSV; tests de integración de esas mejoras |
| Juan Aragón | 18 | Reserva de stock (pantalla, interfaces y servicio con estado), historial de reservas con filtros, bloqueo optimista, cancelar un pedido devuelve el stock, ADR sobre stateful vs stateless (05 y 08/09) |

## Ejemplo (el de Felipe Forte, ya cargado en USO-DE-IA.md)

| Pregunta | Respuesta de ejemplo |
|---|---|
| Herramientas | Claude Code (Anthropic, Claude Sonnet 5.5) |
| Para qué | Implementación y revisión de código, tests, documentación de testing, lectura de los resultados del CI y de SonarCloud |
| Validó a mano | Cada número del informe de ejecución contra la corrida real del CI y la API de SonarCloud; el escaneo de secretos; el estado del Trello |
| Descartó o corrigió | La IA contó 25 defectos sin tarjeta y eran 26; el informe decía 0 issues Blocker y SonarCloud tenía 1 (SON-08) |

## Cómo se entrega

Pegar las 5 respuestas en el grupo y Felipe las carga en la fila de cada uno, o editar directamente la fila en `docs/consigna/USO-DE-IA.md`
y avisar. Cuando las tres estén completas, se cambia el estado de «Pendiente» a «Completa» y se regenera el PDF con
`python3 scripts/testing/armar_pdf.py`.
