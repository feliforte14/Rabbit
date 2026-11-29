#!/usr/bin/env python3
"""Arma el PDF único de la entrega de testing (Clase 15) a partir de los documentos de docs/.

Uso (desde la raíz del repo):
    python3 scripts/testing/armar_pdf.py [salida.pdf]

Necesita `pandoc`, Google Chrome (modo headless) y `pdftotext` (para los números de página del índice).
Si cambia un documento, se vuelve a correr. Los links relativos entre documentos se convierten en
links al repositorio en GitHub. El diseño sigue el de la documentación funcional del grupo
(azul #1f3864, naranja #e07020, barra lateral degradada, tablas con cabecera azul y pie «N / total»).
"""
import base64
import html
import os
import re
import subprocess
import sys
import tempfile
from datetime import date

REPO = "https://github.com/feliforte14/Rabbit"
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
GRUPO, DOMINIO = "9", "Logistica"
VERSION = "1.0"
SALIDA = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser(f"~/Desktop/Clase15_Grupo{GRUPO}_{DOMINIO}_Testing.pdf")
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
DISENO = os.path.join(RAIZ, "docs/testing/evidencia/diseno")

# (n.º, integrante, legajo, carrera): los mismos datos que la documentación funcional del grupo
INTEGRANTES = [("1", "Florencia Ayala", "1113600"), ("2", "Felipe Forte", "1136381"),
               ("3", "Juan Aragon", "1166130"), ("4", "Facundo Larghero", "1139770")]
CARRERA = "Ing. en Informática"
DOCENTE = "Matías Gabriel Ruiz"

# (clave, etiqueta, título, descripción para el índice, [documentos], apaisada)
SECCIONES = [
    ("cumpl", "Resumen", "Cumplimiento de los criterios", "G1 a G9 y ejes A a E, con la evidencia de cada uno", ["docs/testing/CUMPLIMIENTO-DE-CRITERIOS.md"], False),
    ("e1", "Entregable 1", "Plan y estrategia de pruebas", "Alcance, niveles, entornos, riesgos y criterios de entrada y salida", ["docs/testing/PLAN-DE-PRUEBAS.md"], False),
    ("e2", "Entregable 2", "Matriz de trazabilidad", "37 historias hasta su test automatizado, resultado y defecto", ["docs/testing/MATRIZ-DE-TRAZABILIDAD.md"], True),
    ("e3", "Entregable 3", "Especificación de casos", "130 casos en Dado / Cuando / Entonces; 44 % negativos o de borde", ["docs/testing/ESPECIFICACION-DE-CASOS.md"], True),
    ("e4", "Entregable 4", "Informe de ejecución", "Totales por nivel, cobertura, mutación, Sonar, carga y estabilidad", ["docs/testing/INFORME-DE-EJECUCION.md"], False),
    ("e5", "Entregable 5", "Registro de defectos", "31 defectos con su tarjeta de Trello, causa raíz y evidencia", ["docs/testing/REGISTRO-DE-DEFECTOS.md"], True),
    ("e6", "Entregable 6", "Informe de seguridad", "Matriz de criterios SEC, ZAP, dependencias y secretos", ["docs/seguridad/INFORME-SEGURIDAD.md"], False),
    ("e7", "Entregable 7", "Declaración y plan de IA", "Declaración del equipo, plan y pruebas de la IA del producto", ["docs/consigna/USO-DE-IA.md", "docs/testing/PRUEBAS-DE-IA.md"], False),
    ("e8", "Entregable 8", "Lecciones aprendidas", "Tres defectos que llegaron tarde y la prueba que los habría atrapado", ["docs/testing/LECCIONES-APRENDIDAS.md"], False),
]

# Secciones de apoyo que se omiten en el PDF para dejar lo esencial (siguen completas en el repositorio).
OMITIR = {
    "docs/consigna/USO-DE-IA.md": ["IA dentro del producto (funcionalidad)", "IA como asistente de desarrollo: qué se hizo con Claude Code"],
    "docs/testing/PLAN-DE-PRUEBAS.md": ["7. Cronograma"],
    "docs/testing/PRUEBAS-DE-IA.md": ["Riesgos conocidos"],
    "docs/testing/LECCIONES-APRENDIDAS.md": ["Un cuarto caso, de esta misma semana: SEG-02"],
}
# Textos que se reemplazan por una versión corta: (desde, hasta, reemplazo). «hasta» no se incluye.
RECORTES = {
    "docs/testing/INFORME-DE-EJECUCION.md": [("**Code smells: 224 abiertos**", "## 5. Rendimiento",
        "**Code smells: 224 abiertos**, de severidad menor y dejados a propósito (la mayoría son `java:S6813`, inyección por campo, la convención de Jakarta EE). "
        "La cobertura de la capa de negocio la mide JaCoCo (punto 2). La captura del Quality Gate está en el anexo.\n\n")],
    "docs/testing/ESPECIFICACION-DE-CASOS.md": [("## Cómo leer las columnas", "## Resumen", ""), ("## Resumen", "## Casos",
        "**130 casos: 73 positivos, 48 negativos y 9 de borde; 57 de 130 = 44 % negativos o de borde** (el mínimo exigido es 40 %).\n\n")],
    "docs/testing/CUMPLIMIENTO-DE-CRITERIOS.md": [("Resumen para el QA y para quien evalúa", "Versión probada:", "")],
}

EVIDENCIA = [
    ("sonarcloud-quality-gate-2026-11-29.jpg", "Figura 1 · SonarCloud: Quality Gate aprobado («Passed: All conditions passed»), 224 issues abiertos y 0,7 % de duplicación, con el análisis posterior a la corrección de SON-08. Captura del 29/11/2026."),
    ("ci-029594d-2026-11-29.jpg", "Figura 2 · GitHub Actions: workflow CI sobre el commit 029594d (rama main), éxito en 6 min 25 s, con los jobs de build, SonarCloud, secretos, compose, contrato y E2E (42 pruebas de punta a punta)."),
    ("estabilidad-029594d-2026-11-29.jpg", "Figura 3 · GitHub Actions: workflow Estabilidad sobre 029594d, las 3 vueltas del CI (con las pruebas nuevas) y la comparación en verde (16 min 48 s): 0 pruebas inestables."),
]

# franjas de cifras de la página 2 (medidas sobre 029594d, 29/11/2026)
FRANJA_1 = [("Historias", "37"), ("Criterios", "130"), ("Casos de prueba", "130"), ("Unitarias", "1281"), ("Integración", "51"), ("Punta a punta", "42"), ("Defectos", "31")]
FRANJA_2 = [("Cobertura", "98,2 %"), ("Mutación", "88,5 %"), ("p95 en carga", "73 ms"), ("Quality Gate", "OK"), ("Accesibilidad", "100"), ("Estabilidad", "3 / 3"), ("Abiertos", "0")]

CSS = """
@page { size: A4 portrait; margin: 15mm 15mm 17mm 15mm;
  @bottom-left { content: "Rabbit · Criterios de testing · Grupo 09"; font: 8pt Helvetica, Arial, sans-serif; color: #8a94a3; }
  @bottom-right { content: counter(page) " / " counter(pages); font: 8pt Helvetica, Arial, sans-serif; color: #8a94a3; } }
@page apaisada { size: A4 landscape; margin: 10mm 11mm 14mm 11mm;
  @bottom-left { content: "Rabbit · Criterios de testing · Grupo 09"; font: 8pt Helvetica, Arial, sans-serif; color: #8a94a3; }
  @bottom-right { content: counter(page) " / " counter(pages); font: 8pt Helvetica, Arial, sans-serif; color: #8a94a3; } }
@page portada { margin: 0; @bottom-left { content: none; } @bottom-right { content: none; } }
:root { --azul: #1f3864; --naranja: #e07020; --texto: #2b2f36; --gris: #6b7480; --linea: #dde4ee; --fondo: #f6f8fb; }
* { box-sizing: border-box; }
body { font-family: -apple-system, 'Helvetica Neue', Helvetica, Arial, sans-serif; font-size: 9pt; line-height: 1.38; color: var(--texto); margin: 0; }
h1 { font-size: 21pt; color: var(--azul); margin: 2px 0 12px; padding-bottom: 7px; border-bottom: 1.4px solid var(--naranja); line-height: 1.15; }
h2 { font-size: 13.5pt; color: var(--azul); margin: 16px 0 6px; line-height: 1.2; }
h3 { font-size: 11pt; color: var(--azul); margin: 12px 0 4px; }
h1, h2, h3, h4 { page-break-after: avoid; break-after: avoid; }
h4 { font-size: 9.8pt; color: var(--azul); margin: 9px 0 3px; }
p { margin: 5px 0 7px; }
ul, ol { margin: 4px 0 8px; padding-left: 20px; } li { margin: 2px 0; }
a { color: #1f4f8f; text-decoration: underline; text-decoration-color: #9db3d3; }
strong { color: #1d2430; }
code { font-family: Menlo, Consolas, monospace; font-size: 7.9pt; background: #eef1f5; padding: 0 3px; border-radius: 3px; overflow-wrap: anywhere; color: #2b3a55; }
pre { background: #eef1f5; padding: 7px 9px; border-radius: 4px; font-size: 7.8pt; white-space: pre-wrap; overflow-wrap: anywhere; }
pre code { background: none; padding: 0; }
blockquote { border-left: 3px solid var(--naranja); background: var(--fondo); margin: 8px 0; padding: 5px 12px; color: #3b4452; }
hr { border: 0; border-top: 1px solid var(--linea); margin: 14px 0; }
table { border-collapse: collapse; width: 100%; margin: 6px 0 11px; font-size: 8pt; }
th { background: var(--azul); color: #fff; text-align: left; padding: 5px 6px; font-weight: 700; }
td { border-bottom: 1px solid var(--linea); padding: 2.6px 6px; vertical-align: top; overflow-wrap: anywhere; line-height: 1.32; }
tr:nth-child(even) td { background: #f9fbfd; }
tr { page-break-inside: avoid; }
thead { display: table-header-group; }
td:first-child { color: var(--azul); }
img { max-width: 100%; }

/* píldoras de prioridad (Must / Should / Could) */
.pill { display: inline-block; font-size: 7pt; font-weight: 700; border-radius: 9px; padding: 1px 8px; line-height: 1.35; white-space: nowrap; }
.pill.must { background: var(--azul); color: #fff; } .pill.should { background: var(--naranja); color: #fff; } .pill.could { background: #dde4ee; color: #3b4a63; }

/* portada: barra lateral degradada, logos y tabla de integrantes */
.portada { page: portada; page-break-after: always; height: 297mm; position: relative; padding: 30mm 20mm 0 27mm; }
.portada .barra { position: absolute; left: 0; top: 0; width: 7.5mm; height: 297mm; background: linear-gradient(180deg, #253a63 0%, #945c45 55%, #dd6f21 100%); }
.portada .uade { height: 24mm; display: block; margin-bottom: 36mm; }
.portada .linea { font-size: 10.5pt; letter-spacing: 1.2px; color: #4a5565; text-transform: uppercase; margin-bottom: 14px; }
.portada h1 { font-size: 29pt; border: 0; padding: 0; margin: 0 0 12px; line-height: 1.12; }
.portada .sub { font-size: 12pt; font-weight: 700; color: var(--naranja); margin-bottom: 12mm; }
.portada .rabbit { height: 46mm; display: block; margin-bottom: 20mm; }
.portada table { margin: 0 0 8mm; font-size: 9.6pt; } .portada th { padding: 7px 9px; } .portada td { padding: 6px 9px; }
.portada .pie { display: flex; justify-content: space-between; font-size: 8.5pt; color: #4a5565; margin-top: 4mm; }

/* página 2: datos, cadena de trazabilidad, franjas de cifras e índice */
.pagina { page-break-before: always; }
.encabezado { font-weight: 700; font-size: 9.6pt; color: #1d2430; margin: 0 0 8px; }
.dato td:first-child { width: 22%; color: var(--texto); } .dato th { font-size: 8.6pt; }
.cadena { display: flex; align-items: stretch; gap: 3px; margin: 8px 0 12px; }
.cadena .caja { flex: 1; border: 1.2px solid var(--azul); border-radius: 5px; padding: 6px 4px; text-align: center; background: #fff; }
.cadena .caja b { display: block; font-size: 9pt; color: var(--azul); } .cadena .caja span { font-size: 6.9pt; color: var(--gris); display: block; line-height: 1.2; }
.cadena .caja.fin { border-color: var(--naranja); background: #fff6ef; } .cadena .caja.fin b { color: var(--naranja); }
.cadena .flecha { align-self: center; color: var(--naranja); font-size: 10pt; }
.franja { width: 100%; margin: 6px 0 4px; } .franja th { text-align: center; font-size: 7.8pt; padding: 6px 4px; line-height: 1.2; }
.franja td { text-align: center; font-size: 15pt; font-weight: 700; color: var(--azul); border-bottom: 1px solid var(--linea); padding: 7px 2px; background: #fff !important; }
.indice-titulo { font-size: 17pt; color: var(--azul); border-bottom: 1.4px solid var(--naranja); padding-bottom: 5px; margin: 14px 0 10px; font-weight: 700; }
.indice { column-count: 2; column-gap: 16mm; }
.entrada { break-inside: avoid; margin-bottom: 7px; }
.entrada .fila { display: flex; align-items: baseline; font-weight: 700; color: var(--azul); font-size: 9.6pt; }
.entrada .fila .p { flex: none; } .entrada .fila .t { flex: none; padding-right: 3px; }
.entrada .fila .pt { flex: 1; border-bottom: 1px dotted #9aa6b6; margin: 0 4px 3px; }
.entrada .desc { font-size: 7.9pt; color: var(--gris); margin-left: 0; line-height: 1.25; }

/* secciones */
.seccion { page-break-before: always; }
.seccion.apaisada { page: apaisada; }
.etiqueta { font-size: 8.6pt; letter-spacing: 1.6px; text-transform: uppercase; color: var(--naranja); font-weight: 700; margin-bottom: 1px; }
.registro td:first-child, .registro th:first-child { min-width: 54px; overflow-wrap: normal; }
.registro td:nth-child(2) { min-width: 100px; font-size: 6.9pt; overflow-wrap: normal; }
.espec td:nth-child(1), .espec td:nth-child(2), .espec td:nth-last-child(2), .espec td:nth-last-child(1) { white-space: nowrap; }
.seccion:not(.apaisada) td:first-child { min-width: 80px; overflow-wrap: normal; }
.compacto { font-size: 8.7pt; line-height: 1.34; } .compacto table { font-size: 7.5pt; } .compacto td { padding: 2px 5px; } .compacto h2 { margin: 11px 0 4px; } .compacto h3 { margin: 8px 0 3px; }
.apaisada table { font-size: 6.8pt; margin: 4px 0 8px; } .apaisada td { padding: 1.2px 4px; line-height: 1.2; } .apaisada th { padding: 3px 5px; }
.apaisada td:first-child, .apaisada th:first-child { min-width: 46px; overflow-wrap: normal; }
figure { margin: 6px 0 10px; page-break-inside: avoid; } figure img { border: 1px solid var(--linea); border-radius: 4px; max-height: 46mm; width: auto; display: block; }
figcaption { font-size: 8.4pt; color: var(--gris); margin-top: 4px; }
"""


def b64(nombre, mime="image/png"):
    ruta = os.path.join(DISENO, nombre)
    return f"data:{mime};base64,{base64.b64encode(open(ruta, 'rb').read()).decode()}" if os.path.exists(ruta) else ""


def pildoras(h):
    """Convierte Must / Should / Could (solos o como «Alta (Must)») en píldoras de color."""
    def cambia(m):
        nivel = m.group(2).lower()
        return f'{m.group(1)}<span class="pill {nivel}">{m.group(2)}</span></td>'
    h = re.sub(r"(<td[^>]*>)(?:\w+ \()?(Must|Should|Could)\)?</td>", cambia, h)
    return h


def md_a_html(ruta_rel):
    """Convierte un .md a HTML con pandoc, reescribiendo los links relativos a links de GitHub."""
    ruta = os.path.join(RAIZ, ruta_rel)
    texto = open(ruta, encoding="utf-8").read()
    base = os.path.dirname(ruta_rel)

    def link(m):
        etiqueta, destino = m.group(1), m.group(2)
        if re.match(r"^(https?:|#|mailto:)", destino):
            return m.group(0)
        ruta_dest, _, ancla = destino.partition("#")
        absoluta = os.path.normpath(os.path.join(base, ruta_dest))
        tipo = "tree" if os.path.isdir(os.path.join(RAIZ, absoluta)) else "blob"
        return f"[{etiqueta}]({REPO}/{tipo}/main/{absoluta}" + (f"#{ancla}" if ancla else "") + ")"

    omitidas = []
    for titulo in OMITIR.get(ruta_rel, []):
        m = re.search(r"(?m)^(#{2,3}) " + re.escape(titulo) + r"\s*$", texto)
        if not m:
            continue
        nivel = len(m.group(1))
        sig = re.search(r"(?m)^#{1," + str(nivel) + r"} ", texto[m.end():])
        fin = m.end() + sig.start() if sig else len(texto)
        texto = texto[:m.start()] + texto[fin:]
        omitidas.append(titulo)
    for desde, hasta, nuevo in RECORTES.get(ruta_rel, []):
        i = texto.find(desde)
        j = texto.find(hasta, i + len(desde)) if i >= 0 else -1
        if i >= 0 and j >= 0:
            texto = texto[:i] + nuevo + texto[j:]
    if omitidas:
        texto = texto.rstrip() + "\n\n*Se omiten en este PDF (están completas en `" + ruta_rel + "`): " + "; ".join(omitidas) + ".*\n"
    if "INFORME-DE-EJECUCION" in ruta_rel and "### H1." in texto:  # el detalle de mediciones viejas queda en el repo
        texto = texto[:texto.index("### H1.")].rstrip() + "\n\n*El detalle de las mediciones anteriores (H1 y H2) está en `docs/testing/INFORME-DE-EJECUCION.md`.*\n"
    texto = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, texto)
    registro = "REGISTRO-DE-DEFECTOS" in ruta_rel
    if registro:  # el enlace corto de Trello se muestra abreviado; el link sigue completo
        texto = re.sub(r"(?<![(\[])https://trello\.com/c/(\w+)", lambda m: f"[trello.com/c/{m.group(1)}](https://trello.com/c/{m.group(1)})", texto)
    out = subprocess.run(["pandoc", "-f", "gfm", "-t", "html"], input=texto, capture_output=True, text=True, check=True)
    h = pildoras(out.stdout)
    if "ESPECIFICACION-DE-CASOS" in ruta_rel:
        return f'<div class="espec">{h}</div>'
    return f'<div class="registro">{h}</div>' if registro else h


def commit():
    r = subprocess.run(["git", "rev-parse", "--short", "v1.0-final^{commit}"], cwd=RAIZ, capture_output=True, text=True).stdout.strip()
    return r or "?"


def portada():
    filas = "".join(f"<tr><td>{n}</td><td>{html.escape(nom)}</td><td>{leg}</td><td>{CARRERA}</td></tr>" for n, nom, leg in INTEGRANTES)
    return f"""<section class="portada"><div class="barra"></div>
<img class="uade" src="{b64('logo-uade.png')}"/>
<div class="linea">Desarrollo de Aplicaciones II · 3.4.218 · Prueba del sistema (Clase 15)</div>
<h1>Criterios de Testing y Aseguramiento de Calidad</h1>
<div class="sub">Rabbit · Plataforma de logística de última milla</div>
<img class="rabbit" src="{b64('logo-rabbit.png')}"/>
<table><tr><th style="width:7%">#</th><th>Integrante</th><th>Legajo</th><th>Carrera</th></tr>{filas}</table>
<div class="pie"><span><b>Grupo 09</b> · Comisión Lunes TM · Docente: {DOCENTE}</span><span>Versión {VERSION} · {date.today().strftime('%d/%m/%Y')} · 2.º cuatrimestre 2026</span></div>
</section>"""


def franja(items):
    cab = "".join(f"<th>{html.escape(t)}</th>" for t, _ in items)
    val = "".join(f"<td>{v}</td>" for _, v in items)
    return f'<table class="franja"><tr>{cab}</tr><tr>{val}</tr></table>'


def indice(paginas):
    entradas = ""
    for clave, etiqueta, titulo, desc, _, _ in SECCIONES:
        pg = paginas.get(clave, "")
        entradas += (f'<div class="entrada"><div class="fila"><span class="t">{html.escape(etiqueta)} · {html.escape(titulo)}</span><span class="pt"></span><span class="p">{pg}</span></div>'
                     f'<div class="desc">{html.escape(desc)}</div></div>')
    entradas += f'<div class="entrada"><div class="fila"><span class="t">Anexo · Enlaces y evidencia</span><span class="pt"></span><span class="p">{paginas.get("anexoA", "")}</span></div><div class="desc">Repositorio, CI, SonarCloud, Postman, Trello y capturas</div></div>'
    cadena = ("".join([
        '<div class="caja"><b>HU-01</b><span>historia de usuario</span></div><div class="flecha">→</div>',
        '<div class="caja"><b>CA-01.1</b><span>criterio (Gherkin)</span></div><div class="flecha">→</div>',
        '<div class="caja"><b>CP-01.1</b><span>caso de prueba</span></div><div class="flecha">→</div>',
        '<div class="caja"><b>ApiRestIT</b><span>test automatizado</span></div><div class="flecha">→</div>',
        f'<div class="caja"><b>{commit()}</b><span>resultado en el CI</span></div><div class="flecha">→</div>',
        '<div class="caja fin"><b>CON-02</b><span>defecto, si hay</span></div>']))
    datos = [("Documento", "Plan, matriz, casos, informes de ejecución y de seguridad, registro de defectos, declaración de IA y lecciones aprendidas (entregables del QA)"),
             ("Estándares", "ISO/IEC/IEEE 29119-3 (documentación de pruebas) · Gherkin para los criterios · OWASP ASVS 5.0 y API Security Top 10 para la seguridad"),
             ("Versión probada", f"Etiqueta <code>v1.0-final</code> (commit <code>{commit()}</code>); el CI y las pruebas corrieron sobre <code>029594d</code> y la etiqueta suma solo documentación · {date.today().strftime('%d/%m/%Y')}"),
             ("QA responsable", "Felipe Forte"),
             ("Fuente versionada", "<code>docs/testing/</code> y <code>scripts/testing/armar_pdf.py</code> en el repositorio"),
             ("Seguimiento", 'Trello: <a href="https://trello.com/b/9RM3cIkR/rabbit">trello.com/b/9RM3cIkR/rabbit</a> (aceptado por la cátedra en lugar de Jira)'),
             ("Pendientes declarados", "28 casos con pasos manuales sin ejecutar · respuesta real del modelo de IA (falta saldo en la cuenta)")]
    filas = "".join(f"<tr><td>{k}</td><td>{v}</td></tr>" for k, v in datos)
    return f"""<section class="pagina"><div class="encabezado">Grupo 9 · Lunes TM · Desarrollo de Aplicaciones II (3.4.218) · UADE · 2.º cuatrimestre 2026</div>
<table class="dato"><tr><th style="width:22%">Dato</th><th>Valor</th></tr>{filas}</table>
<p>Cada historia baja a criterios de aceptación, cada criterio a un caso de prueba y cada caso a un test automatizado con su resultado en el CI y, si falló alguna vez, su defecto. La cadena completa está en el entregable 2.</p>
<div class="cadena">{cadena}</div>
{franja(FRANJA_1)}{franja(FRANJA_2)}
<div class="indice-titulo">Contenido</div><div class="indice">{entradas}</div>
</section>"""


def seccion(clave, etiqueta, titulo, desc, docs, apaisada):
    clase = "seccion apaisada" if apaisada else "seccion"
    if clave in ("cumpl", "e7"):
        clase += " compacto"
    partes = [f'<section class="{clase}" id="{clave}"><div class="etiqueta">{html.escape(etiqueta)}</div>']
    for i, d in enumerate(docs):
        partes.append(md_a_html(d))
        if i < len(docs) - 1:
            partes.append("<hr/>")
    partes.append("</section>")
    return "\n".join(partes)


def anexos():
    enlaces = [
        ("Repositorio", REPO),
        ("Tablero de seguimiento (Trello)", "https://trello.com/b/9RM3cIkR/rabbit"),
        ("SonarCloud", "https://sonarcloud.io/project/overview?id=feliforte14_Rabbit"),
        ("Colección de Postman", f"{REPO}/blob/main/docs/pruebas/Rabbit.postman_collection.json"),
        ("CI sobre 029594d", f"{REPO}/actions/runs/46271926506"),
        ("Seguridad (ZAP, Trivy, OSV, gitleaks)", f"{REPO}/actions/runs/46271926533"),
        ("Carga (k6)", f"{REPO}/actions/runs/46271926532"),
        ("CodeQL", f"{REPO}/actions/runs/46271926927"),
        ("Estabilidad (3 vueltas)", f"{REPO}/actions/runs/46272639367"),
    ]
    filas = "".join(f'<tr><td>{html.escape(t)}</td><td><a href="{u}">{u}</a></td></tr>' for t, u in enlaces)
    figs = ""
    for archivo, pie in EVIDENCIA:
        ruta = os.path.join(RAIZ, "docs/testing/evidencia", archivo)
        if os.path.exists(ruta):
            data = base64.b64encode(open(ruta, "rb").read()).decode()
            figs += f'<figure><img src="data:image/jpeg;base64,{data}"/><figcaption>{html.escape(pie)}</figcaption></figure>'
    return (f'<section class="seccion" id="anexoA"><div class="etiqueta">Anexo</div><h1>Enlaces y evidencia gráfica</h1>'
            f'<table><tr><th>Qué</th><th>Dónde</th></tr>{filas}</table>{figs}</section>')


def documento(paginas):
    cuerpo = [portada(), indice(paginas)]
    for s in SECCIONES:
        cuerpo.append(seccion(*s))
    cuerpo.append(anexos())
    return (f'<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Clase15_Grupo{GRUPO}_{DOMINIO}_Testing</title>'
            f'<style>{CSS}</style></head><body>{"".join(cuerpo)}</body></html>')


def a_pdf(contenido, salida):
    with tempfile.TemporaryDirectory() as tmp:
        ruta_html = os.path.join(tmp, "testing.html")
        open(ruta_html, "w", encoding="utf-8").write(contenido)
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={salida}", f"file://{ruta_html}"],
                       check=True, capture_output=True, timeout=300)


def paginas_de_las_secciones(pdf):
    """Busca en qué página empieza cada sección (la etiqueta aparece al principio de la página)."""
    texto = subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True).stdout.split("\f")
    hallado, desde = {}, None
    for n, p in enumerate(texto):
        if "Contenido" in p and "Dato" in p:
            desde = n + 1
            break
    if desde is None:
        return hallado
    claves = [(c, etiqueta) for c, etiqueta, *_ in SECCIONES] + [("anexoA", "Anexo")]
    pos = desde
    for clave, etiqueta in claves:
        for n in range(pos, len(texto)):
            cabeza = "\n".join(texto[n].strip().split("\n")[:3]).lower()
            if etiqueta.lower() in cabeza:
                hallado[clave] = n + 1
                pos = n + 1
                break
    return hallado


def main():
    with tempfile.TemporaryDirectory() as tmp:
        borrador = os.path.join(tmp, "borrador.pdf")
        a_pdf(documento({}), borrador)           # 1.ª pasada: para saber en qué página cae cada sección
        paginas = paginas_de_las_secciones(borrador)
    a_pdf(documento(paginas), SALIDA)            # 2.ª pasada: con el índice completo
    n = len(subprocess.run(["pdftotext", SALIDA, "-"], capture_output=True, text=True).stdout.split("\f")) - 1
    print("PDF:", SALIDA, f"({os.path.getsize(SALIDA)//1024} KB, {n} páginas)", "· índice:", paginas)


if __name__ == "__main__":
    main()
