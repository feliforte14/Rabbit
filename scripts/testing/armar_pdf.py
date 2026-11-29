#!/usr/bin/env python3
"""Arma el PDF único de la entrega de testing (Clase 15) a partir de los documentos de docs/.

Uso (desde la raíz del repo):
    python3 scripts/testing/armar_pdf.py [salida.pdf]

Necesita `pandoc`, Google Chrome (modo headless) y `pdftotext` (para los números de página del índice).
Si cambia un documento, se vuelve a correr. Los links relativos entre documentos se convierten en
links al repositorio en GitHub.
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
SALIDA = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser(f"~/Desktop/Clase15_Grupo{GRUPO}_{DOMINIO}_Testing.pdf")
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")

INTEGRANTES = [("Felipe Forte", "QA responsable"), ("Florencia Ayala", ""), ("Facundo Larghero", ""), ("Juan Aragón", "")]

# (clave, chip, título, [documentos], apaisada)
SECCIONES = [
    ("cumpl", "Resumen", "Cumplimiento de los criterios", ["docs/testing/CUMPLIMIENTO-DE-CRITERIOS.md"], False),
    ("e1", "Entregable 1", "Plan y estrategia de pruebas", ["docs/testing/PLAN-DE-PRUEBAS.md"], False),
    ("e2", "Entregable 2", "Matriz de trazabilidad", ["docs/testing/MATRIZ-DE-TRAZABILIDAD.md"], True),
    ("e3", "Entregable 3", "Especificación de casos", ["docs/testing/ESPECIFICACION-DE-CASOS.md"], True),
    ("e4", "Entregable 4", "Informe de ejecución", ["docs/testing/INFORME-DE-EJECUCION.md"], False),
    ("e5", "Entregable 5", "Registro de defectos", ["docs/testing/REGISTRO-DE-DEFECTOS.md"], True),
    ("e6", "Entregable 6", "Informe de seguridad", ["docs/seguridad/INFORME-SEGURIDAD.md"], False),
    ("e7", "Entregable 7", "Declaración y plan de IA", ["docs/consigna/USO-DE-IA.md", "docs/testing/PRUEBAS-DE-IA.md"], False),
    ("e8", "Entregable 8", "Lecciones aprendidas", ["docs/testing/LECCIONES-APRENDIDAS.md"], False),
]

EVIDENCIA = [
    ("sonarcloud-quality-gate-2026-11-29.jpg", "SonarCloud: Quality Gate aprobado (\"Passed: All conditions passed\"), 225 issues abiertos y 0,7 % de duplicación. Captura del 29/11/2026."),
    ("ci-e57a623-2026-11-29.jpg", "GitHub Actions: workflow CI sobre el commit e57a623 (rama main), éxito en 8 min 26 s, con los jobs de build, SonarCloud, secretos, compose, contrato y E2E."),
    ("estabilidad-e57a623-2026-11-29.jpg", "GitHub Actions: workflow Estabilidad sobre e57a623, las 3 vueltas del CI y la comparación en verde (13 min 6 s): 0 pruebas inestables."),
]

CIFRAS = [
    ("1281", "pruebas unitarias", "0 fallas"),
    ("51", "pruebas de integración", "base y broker reales"),
    ("25", "pruebas de punta a punta", "Playwright + axe"),
    ("98,2 %", "cobertura de negocio", "ramas 92,1 %"),
    ("88,5 %", "mutación (PIT)", "mínimo 60 %"),
    ("73 ms", "p95 bajo carga", "0 % de errores"),
    ("OK", "Quality Gate", "SonarCloud"),
    ("100", "accesibilidad", "9 pantallas"),
    ("3 / 3", "vueltas sin pruebas inestables", "Estabilidad"),
    ("0", "defectos abiertos", "31 registrados"),
]

# semáforo de G1 a G9 (resumen; el detalle está en CUMPLIMIENTO-DE-CRITERIOS.md)
SEMAFORO = [("G1", "Build en un comando", "ok"), ("G2", "Etiqueta de release", "ok"), ("G3", "CI en verde", "ok"),
            ("G4", "Entregables", "ok"), ("G5", "Seguimiento (Trello)", "parcial"), ("G6", "Sin secretos", "ok"),
            ("G7", "Demo en vivo", "ok"), ("G8", "Declaración de IA", "falta"), ("G9", "Honestidad", "ok")]

CSS = """
@page { size: A4 portrait; margin: 13mm 13mm 15mm 13mm;
  @bottom-left { content: "Rabbit · Grupo 9 · Criterios de testing"; font: 7.5pt Helvetica, Arial, sans-serif; color: #7b8794; }
  @bottom-right { content: "Página " counter(page); font: 7.5pt Helvetica, Arial, sans-serif; color: #7b8794; } }
@page apaisada { size: A4 landscape; margin: 9mm 10mm 13mm 10mm;
  @bottom-left { content: "Rabbit · Grupo 9 · Criterios de testing"; font: 7.5pt Helvetica, Arial, sans-serif; color: #7b8794; }
  @bottom-right { content: "Página " counter(page); font: 7.5pt Helvetica, Arial, sans-serif; color: #7b8794; } }
@page portada { margin: 0; @bottom-left { content: none; } @bottom-right { content: none; } }
:root { --tinta: #14213d; --acento: #0e7c86; --suave: #eef4f6; --linea: #d3dde2; --texto: #1d2733; --gris: #5b6773; }
* { box-sizing: border-box; }
body { font-family: -apple-system, 'Helvetica Neue', Helvetica, Arial, sans-serif; font-size: 9pt; line-height: 1.38; color: var(--texto); margin: 0; }
h1 { font-size: 18pt; color: var(--tinta); margin: 4px 0 10px; line-height: 1.2; }
h2 { font-size: 12pt; color: var(--tinta); margin: 13px 0 5px; padding-bottom: 3px; border-bottom: 2px solid var(--acento); }
h3 { font-size: 10.8pt; color: var(--acento); margin: 12px 0 4px; }
h4 { font-size: 10pt; color: var(--tinta); margin: 10px 0 3px; }
p { margin: 5px 0 7px; }
ul, ol { margin: 4px 0 8px; padding-left: 20px; } li { margin: 2px 0; }
a { color: #0b5ea8; text-decoration: none; }
code { font-family: Menlo, Consolas, monospace; font-size: 8pt; background: #eceff3; padding: 0 3px; border-radius: 3px; overflow-wrap: anywhere; }
pre { background: #eceff3; padding: 7px 9px; border-radius: 4px; font-size: 7.8pt; white-space: pre-wrap; overflow-wrap: anywhere; }
pre code { background: none; padding: 0; }
blockquote { border-left: 4px solid var(--acento); background: var(--suave); margin: 8px 0; padding: 5px 12px; color: #33424f; }
hr { border: 0; border-top: 1px solid var(--linea); margin: 14px 0; }
table { border-collapse: collapse; width: 100%; margin: 5px 0 9px; font-size: 7.8pt; }
th { background: var(--tinta); color: #fff; text-align: left; padding: 3px 5px; font-weight: 600; }
td { border: 1px solid var(--linea); padding: 2px 5px; vertical-align: top; overflow-wrap: anywhere; line-height: 1.3; }
tr:nth-child(even) td { background: #f6f9fa; }
tr { page-break-inside: avoid; }
thead { display: table-header-group; }
img { max-width: 100%; }

/* portada */
.portada { page: portada; page-break-after: always; height: 297mm; position: relative; background: #fff; }
.portada .banda { background: var(--tinta); color: #fff; padding: 34mm 22mm 14mm; }
.portada .etiqueta { font-size: 10pt; letter-spacing: 2px; text-transform: uppercase; color: #8fd3d9; margin-bottom: 8px; }
.portada h1 { color: #fff; font-size: 30pt; line-height: 1.1; margin: 0 0 10px; }
.portada .lema { font-size: 13pt; color: #cfe6ea; }
.portada .acento { height: 5px; background: var(--acento); }
.portada .cuerpo { padding: 14mm 22mm; }
.portada h2 { border: 0; font-size: 11pt; color: var(--acento); text-transform: uppercase; letter-spacing: 1.5px; margin: 0 0 8px; }
.integrantes { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 14px; }
.integrante { border: 1px solid var(--linea); border-left: 4px solid var(--acento); border-radius: 4px; padding: 7px 12px; min-width: 150px; background: var(--suave); }
.integrante b { display: block; font-size: 11pt; color: var(--tinta); } .integrante span { font-size: 8.5pt; color: var(--gris); }
.datos { width: 100%; font-size: 9.5pt; margin: 4px 0 14px; } .datos td { border: 0; border-bottom: 1px solid var(--linea); padding: 5px 4px; background: none !important; } .datos td:first-child { color: var(--gris); width: 32%; }
.aviso { background: #fff6e0; border: 1px solid #e3b95f; border-radius: 4px; padding: 7px 12px; font-size: 9pt; margin-top: 10px; }

/* índice y resumen */
.pagina { page-break-before: always; }
.toc { width: 100%; font-size: 10pt; border-collapse: collapse; } .toc td { border: 0; border-bottom: 1px dotted #b5c1c9; padding: 6px 2px; background: none !important; }
.toc td.n { color: var(--acento); font-weight: 700; width: 120px; } .toc td.p { text-align: right; width: 50px; color: var(--gris); }
.cifras { display: flex; flex-wrap: wrap; gap: 8px; margin: 8px 0 12px; }
.cifra { flex: 1 1 130px; min-width: 130px; border: 1px solid var(--linea); border-top: 4px solid var(--acento); border-radius: 5px; padding: 8px 10px; background: #fff; }
.cifra b { display: block; font-size: 19pt; color: var(--tinta); line-height: 1.1; } .cifra span { font-size: 8.5pt; color: var(--texto); display: block; } .cifra i { font-size: 7.8pt; color: var(--gris); font-style: normal; }
.semaforo { display: flex; flex-wrap: wrap; gap: 6px; margin: 6px 0 10px; }
.sem { border-radius: 4px; padding: 5px 9px; font-size: 8.5pt; color: #fff; min-width: 128px; } .sem b { display: block; font-size: 10pt; }
.sem.ok { background: #1c7a45; } .sem.parcial { background: #b36b00; } .sem.falta { background: #b3261e; }
.leyenda { font-size: 8.5pt; color: var(--gris); }

/* secciones */
.seccion { page-break-before: always; }
.seccion.apaisada { page: apaisada; }
.chip { display: inline-block; background: var(--acento); color: #fff; font-size: 8pt; letter-spacing: 1px; text-transform: uppercase; padding: 2px 9px; border-radius: 10px; margin-bottom: 3px; }
.registro td:first-child, .registro th:first-child { min-width: 54px; overflow-wrap: normal; }
.registro td:nth-child(2) { min-width: 100px; font-size: 7pt; overflow-wrap: normal; }
.seccion:not(.apaisada) td:first-child { min-width: 80px; overflow-wrap: normal; }
.espec td:nth-child(1), .espec td:nth-child(2), .espec td:nth-last-child(2), .espec td:nth-last-child(1) { white-space: nowrap; }
.apaisada table { font-size: 6.9pt; } .apaisada td { padding: 1.5px 4px; line-height: 1.25; }
.apaisada td:first-child, .apaisada th:first-child { min-width: 46px; overflow-wrap: normal; }
figure { margin: 6px 0 9px; page-break-inside: avoid; } figure img { border: 1px solid var(--linea); border-radius: 4px; max-height: 66mm; width: auto; display: block; }
figcaption { font-size: 8.6pt; color: var(--gris); margin-top: 4px; }
"""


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

    if "INFORME-DE-EJECUCION" in ruta_rel and "### H1." in texto:  # el detalle de mediciones viejas queda en el repo
        texto = texto[:texto.index("### H1.")].rstrip() + "\n\n*El detalle de las mediciones anteriores (H1 y H2) está en `docs/testing/INFORME-DE-EJECUCION.md`.*\n"
    texto = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, texto)
    registro = "REGISTRO-DE-DEFECTOS" in ruta_rel
    if registro:  # el enlace corto de Trello se muestra abreviado; el link sigue completo
        texto = re.sub(r"(?<![(\[])https://trello\.com/c/(\w+)", lambda m: f"[trello.com/c/{m.group(1)}](https://trello.com/c/{m.group(1)})", texto)
    out = subprocess.run(["pandoc", "-f", "gfm", "-t", "html"], input=texto, capture_output=True, text=True, check=True)
    h = out.stdout
    if "ESPECIFICACION-DE-CASOS" in ruta_rel:
        return f'<div class="espec">{h}</div>'
    return f'<div class="registro">{h}</div>' if registro else h


def commit():
    r = subprocess.run(["git", "rev-parse", "--short", "v1.0-final^{commit}"], cwd=RAIZ, capture_output=True, text=True).stdout.strip()
    return r or "?"


def portada():
    ints = "".join(f'<div class="integrante"><b>{html.escape(n)}</b><span>{html.escape(r) or "Integrante"}</span></div>' for n, r in INTEGRANTES)
    return f"""<section class="portada">
<div class="banda"><div class="etiqueta">TP Obligatorio · Clase 15 · Prueba del sistema</div>
<h1>Criterios de Testing y Aseguramiento de Calidad</h1>
<div class="lema">Rabbit · plataforma de logística de última milla</div></div>
<div class="acento"></div>
<div class="cuerpo">
<h2>Integrantes · Grupo {GRUPO}</h2><div class="integrantes">{ints}</div>
<h2>Datos del documento</h2>
<table class="datos">
<tr><td>Materia</td><td>Desarrollo de Aplicaciones II (3.4.218) · UADE · 2.º cuatrimestre 2026</td></tr>
<tr><td>Dominio</td><td>{DOMINIO}</td></tr>
<tr><td>QA responsable</td><td>Felipe Forte</td></tr>
<tr><td>Versión probada</td><td>Etiqueta <code>v1.0-final</code> · commit <code>{commit()}</code></td></tr>
<tr><td>Fecha</td><td>{date.today().strftime('%d/%m/%Y')}</td></tr>
<tr><td>Estructura</td><td>ISO/IEC/IEEE 29119-3 · archivo <code>Clase15_Grupo{GRUPO}_{DOMINIO}_Testing.pdf</code></td></tr>
<tr><td>Repositorio</td><td><a href="{REPO}">{REPO}</a></td></tr>
<tr><td>Seguimiento</td><td><a href="https://trello.com/b/9RM3cIkR/rabbit">trello.com/b/9RM3cIkR/rabbit</a> (aceptado por la cátedra en lugar de Jira)</td></tr>
</table>
<div class="aviso"><b>Pendientes declarados.</b> La declaración de uso de IA de cada integrante (G8), confirmar en SonarCloud la corrección
del defecto SON-08 y registrar la fecha y el responsable de la rotación de las claves expuestas. El resto está medido y documentado;
donde algo no se pudo verificar, el documento lo dice.</div>
</div></section>"""


def indice(paginas):
    filas = ""
    for clave, chip, titulo, _, _ in SECCIONES:
        filas += f'<tr><td class="n">{html.escape(chip)}</td><td>{html.escape(titulo)}</td><td class="p">{paginas.get(clave, "")}</td></tr>'
    filas += f'<tr><td class="n">Anexo A</td><td>Enlaces</td><td class="p">{paginas.get("anexoA", "")}</td></tr>'
    filas += f'<tr><td class="n">Anexo B</td><td>Evidencia gráfica</td><td class="p">{paginas.get("anexoB", "")}</td></tr>'
    cifras = "".join(f'<div class="cifra"><b>{n}</b><span>{t}</span><i>{s}</i></div>' for n, t, s in CIFRAS)
    sem = "".join(f'<div class="sem {e}"><b>{c}</b>{html.escape(t)}</div>' for c, t, e in SEMAFORO)
    return f"""<section class="pagina"><h1>Contenido</h1><table class="toc">{filas}</table>
<h2>Resumen ejecutivo</h2>
<p>Cifras medidas sobre <code>v1.0-final</code> (commit <code>{commit()}</code>, 29/11/2026). El detalle y la evidencia de cada una están en los entregables.</p>
<div class="cifras">{cifras}</div>
<h2>Condiciones de admisibilidad (G1 a G9)</h2>
<div class="semaforo">{sem}</div>
<p class="leyenda"><b style="color:#1c7a45">Verde</b>: cumple con evidencia · <b style="color:#b36b00">Naranja</b>: cumple con una salvedad ·
<b style="color:#b3261e">Rojo</b>: falta. G5: los casos de prueba no están uno por uno en Trello. G8: falta la declaración de cada integrante.</p>
</section>"""


def seccion(clave, chip, titulo, docs, apaisada):
    clase = "seccion apaisada" if apaisada else "seccion"
    partes = [f'<section class="{clase}" id="{clave}"><span class="chip">{html.escape(chip)}</span>']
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
        ("SonarCloud (proyecto feliforte14_Rabbit)", "https://sonarcloud.io/project/overview?id=feliforte14_Rabbit"),
        ("Colección de Postman", f"{REPO}/blob/main/docs/pruebas/Rabbit.postman_collection.json"),
        ("CI sobre v1.0-final", f"{REPO}/actions/runs/46264204980"),
        ("Seguridad (ZAP, Trivy, OSV, gitleaks)", f"{REPO}/actions/runs/46264205091"),
        ("Carga (k6)", f"{REPO}/actions/runs/46264204973"),
        ("CodeQL", f"{REPO}/actions/runs/46264204984"),
        ("Estabilidad (3 vueltas)", f"{REPO}/actions/runs/46265074170"),
        ("Pruebas de contrato", f"{REPO}/blob/main/docs/pruebas/CONTRATO.md"),
        ("Pruebas de punta a punta", f"{REPO}/blob/main/docs/pruebas/E2E.md"),
        ("Flujo de pruebas manuales", f"{REPO}/blob/main/docs/pruebas/FLUJO-DE-PRUEBAS.md"),
    ]
    filas = "".join(f'<tr><td>{html.escape(t)}</td><td><a href="{u}">{u}</a></td></tr>' for t, u in enlaces)
    figs = ""
    for archivo, pie in EVIDENCIA:
        ruta = os.path.join(RAIZ, "docs/testing/evidencia", archivo)
        if os.path.exists(ruta):
            b64 = base64.b64encode(open(ruta, "rb").read()).decode()
            figs += f'<figure><img src="data:image/jpeg;base64,{b64}"/><figcaption>{html.escape(pie)}</figcaption></figure>'
    return (f'<section class="seccion" id="anexoA"><span class="chip">Anexo A</span><h1>Enlaces</h1><table><tr><th>Qué</th><th>Dónde</th></tr>{filas}</table></section>'
            f'<section class="seccion" id="anexoB"><span class="chip">Anexo B</span><h1>Evidencia gráfica</h1>{figs}</section>')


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
    """Busca en qué página empieza cada sección (el chip aparece al principio de la página)."""
    texto = subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True).stdout.split("\f")
    hallado, desde = {}, None
    for n, p in enumerate(texto):
        if "Resumen ejecutivo" in p and "Contenido" in p:
            desde = n + 1
            break
    if desde is None:
        return hallado
    claves = [(c, chip, titulo) for c, chip, titulo, _, _ in SECCIONES] + [("anexoA", "Anexo A", "Enlaces"), ("anexoB", "Anexo B", "Evidencia gráfica")]
    pos = desde
    for clave, chip, titulo in claves:
        for n in range(pos, len(texto)):
            cabeza = "\n".join(texto[n].strip().split("\n")[:3]).lower()
            if chip.lower() in cabeza:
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
