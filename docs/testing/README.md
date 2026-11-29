# Entrega de testing (Clase 15)

Documentos que pide la cátedra en los *Criterios de Testing y Aseguramiento de Calidad* (sección 3), con el estado de cada
uno. El PDF único que se sube a Teams (`Clase15_Grupo<N>_<Dominio>_Testing.pdf`) se arma con estos documentos.

| # | Entregable | Documento | Estado |
|---|---|---|---|
| — | Resumen de cumplimiento (G1 a G9 y ejes A a E) | [CUMPLIMIENTO-DE-CRITERIOS.md](CUMPLIMIENTO-DE-CRITERIOS.md) | Escrito el 29/11/2026; cada afirmación remite a una prueba o a un límite declarado |
| 1 | Plan y estrategia de pruebas | [PLAN-DE-PRUEBAS.md](PLAN-DE-PRUEBAS.md) | Redactado; QA responsable: Felipe Forte |
| 2 | Matriz de trazabilidad | [MATRIZ-DE-TRAZABILIDAD.md](MATRIZ-DE-TRAZABILIDAD.md) | Generada de la documentación funcional; las pruebas manuales están ejecutadas en parte |
| 3 | Especificación de casos | [ESPECIFICACION-DE-CASOS.md](ESPECIFICACION-DE-CASOS.md) | Generada; el QA revisa la columna «Tipo» |
| 4 | Informe de ejecución | [INFORME-DE-EJECUCION.md](INFORME-DE-EJECUCION.md) | Con los números del CI sobre `e57a623` (29/11/2026), Estabilidad incluida; falta la captura del Quality Gate y confirmar SON-08 en SonarCloud |
| 5 | Registro de defectos | [REGISTRO-DE-DEFECTOS.md](REGISTRO-DE-DEFECTOS.md) | Los 31 defectos con el enlace de su tarjeta de Trello (el equipo no usa Jira); falta confirmar severidades y SON-08 |
| 6 | Informe de seguridad | [../seguridad/INFORME-SEGURIDAD.md](../seguridad/INFORME-SEGURIDAD.md) | Hecho; corrida de ZAP del 29/11/2026 y escaneo del historial incluidos |
| 7 | Declaración y plan de IA | [../consigna/USO-DE-IA.md](../consigna/USO-DE-IA.md) | Declaración única del grupo; el plan de IA queda como propuesta a confirmar |
| 7b | Pruebas de la IA | [PRUEBAS-DE-IA.md](PRUEBAS-DE-IA.md) | Hecho; el etiquetado con respuesta real del modelo está sin probar |
| 8 | Lecciones aprendidas | [LECCIONES-APRENDIDAS.md](LECCIONES-APRENDIDAS.md) | Redactado; el equipo revisa la interpretación |

## Cómo armar el PDF único

`python3 scripts/testing/armar_pdf.py` (desde la raíz; necesita `pandoc`, Google Chrome y `pdftotext`) junta estos documentos con una
portada, el índice con números de página, el resumen ejecutivo y los anexos (enlaces y capturas de `evidencia/`) en
`~/Desktop/Clase15_Grupo9_Logistica_Testing.pdf`.

## Pruebas agregadas el 29/11/2026

- `e2e/tests/pendientes.spec.js`: E2E-12 a 14 (lo que figuraba «sin ejecutar») y SEG-7 a 9 (inyección en formularios JSF).
- `e2e/tests/manual.spec.js`: MAN-1 a 6, la prueba del manual de usuario.
- `scripts/testing/resiliencia-broker.sh`: el corte del broker con un broker real (a mano, no está en el CI).
- Detalle y resultados en el [informe de ejecución](INFORME-DE-EJECUCION.md), punto 6.

## Reglas de este directorio

- Los números salen de corridas reales del CI sobre el commit `e57a623` (29/11/2026), al que apunta la etiqueta `v1.0-final`. Después de
  esa corrida solo se cambió la documentación y una constante de `ProveedorClaude` (SON-08, ver el registro de defectos). Si cambia el
  código, hay que actualizar los resultados.
- `MATRIZ-DE-TRAZABILIDAD.md` y `ESPECIFICACION-DE-CASOS.md` se generan desde
  [DOCUMENTACION-FUNCIONAL.md](../funcional/DOCUMENTACION-FUNCIONAL.md) con
  `python3 scripts/testing/generar_documentos.py` (desde la raíz). Si cambia un criterio de aceptación, se vuelve a correr;
  lo que se edite a mano en esos dos archivos se pierde.
