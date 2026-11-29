#!/usr/bin/env python3
"""Arma el PDF único de la entrega de testing (Clase 15) a partir de los documentos de docs/.

Uso (desde la raíz del repo):
    python3 scripts/testing/armar_pdf.py [salida.pdf]

Necesita `pandoc` y Google Chrome (modo headless). Si cambia un documento, se vuelve a correr.
Los links relativos entre documentos se convierten en links al repositorio en GitHub.
"""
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

ENTREGABLES = [
    ("1", "Plan y estrategia de pruebas", ["docs/testing/PLAN-DE-PRUEBAS.md"]),
    ("2", "Matriz de trazabilidad", ["docs/testing/MATRIZ-DE-TRAZABILIDAD.md"]),
    ("3", "Especificación de casos", ["docs/testing/ESPECIFICACION-DE-CASOS.md"]),
    ("4", "Informe de ejecución", ["docs/testing/INFORME-DE-EJECUCION.md"]),
    ("5", "Registro de defectos", ["docs/testing/REGISTRO-DE-DEFECTOS.md"]),
    ("6", "Informe de seguridad", ["docs/seguridad/INFORME-SEGURIDAD.md"]),
    ("7", "Declaración y plan de IA", ["docs/consigna/USO-DE-IA.md", "docs/testing/PRUEBAS-DE-IA.md"]),
    ("8", "Lecciones aprendidas", ["docs/testing/LECCIONES-APRENDIDAS.md"]),
]

CSS = """
@page { size: A4 landscape; margin: 12mm 12mm 14mm 12mm; }
body { font-family: -apple-system, 'Helvetica Neue', Arial, sans-serif; font-size: 9.2pt; line-height: 1.4; color: #1b2430; }
h1 { font-size: 17pt; color: #1f3a5f; border-bottom: 2px solid #1f3a5f; padding-bottom: 3px; margin: 0 0 8px; }
h2 { font-size: 12.5pt; color: #1f3a5f; margin: 14px 0 5px; }
h3 { font-size: 10.5pt; color: #1f3a5f; margin: 10px 0 4px; }
table { border-collapse: collapse; width: 100%; margin: 6px 0 10px; font-size: 7.8pt; table-layout: auto; }
th { background: #1f3a5f; color: #fff; text-align: left; padding: 3px 5px; }
td { border: 1px solid #c9d1dc; padding: 3px 5px; vertical-align: top; overflow-wrap: anywhere; }
tr:nth-child(even) td { background: #f4f6f9; }
tr { page-break-inside: avoid; }
code { font-family: Menlo, Consolas, monospace; font-size: 8pt; background: #eef1f5; padding: 0 2px; border-radius: 2px; }
pre { background: #eef1f5; padding: 6px; font-size: 7.8pt; white-space: pre-wrap; }
pre code { background: none; }
blockquote { border-left: 3px solid #b9c4d3; margin: 6px 0; padding: 2px 10px; color: #3b4757; }
a { color: #1a56a8; text-decoration: none; }
.registro td:first-child, .registro th:first-child { min-width: 54px; overflow-wrap: normal; }
.registro td:nth-child(2) { min-width: 100px; font-size: 7pt; overflow-wrap: normal; }
.seccion { page-break-before: always; }
.portada { page-break-after: always; padding-top: 40px; }
.portada h1 { font-size: 26pt; border: 0; }
.portada .sub { font-size: 12pt; color: #3b4757; margin: 4px 0; }
.nota { background: #fff7e6; border: 1px solid #e0b25c; padding: 6px 10px; margin: 8px 0; }
.ok { color: #16703a; font-weight: 600; } .parcial { color: #a15c00; font-weight: 600; } .falta { color: #b3261e; font-weight: 600; }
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

    texto = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, texto)
    registro = "REGISTRO-DE-DEFECTOS" in ruta_rel
    if registro:  # el enlace corto de Trello se muestra abreviado; el link sigue completo
        texto = re.sub(r"(?<![(\[])https://trello\.com/c/(\w+)", lambda m: f"[trello.com/c/{m.group(1)}](https://trello.com/c/{m.group(1)})", texto)
    out = subprocess.run(["pandoc", "-f", "gfm", "-t", "html"], input=texto, capture_output=True, text=True, check=True)
    return f'<div class="registro">{out.stdout}</div>' if registro else out.stdout


def commit():
    return subprocess.run(["git", "rev-parse", "--short", "v1.0-final^{commit}"], cwd=RAIZ, capture_output=True, text=True).stdout.strip() or "?"


def portada():
    filas = "".join(f"<li>{n}. {html.escape(t)}</li>" for n, t, _ in ENTREGABLES)
    return f"""<div class="portada">
<h1>Criterios de Testing y Aseguramiento de Calidad</h1>
<p class="sub"><b>Rabbit</b>: plataforma de logística de última milla · Desarrollo de Aplicaciones II (3.4.218) · UADE</p>
<p class="sub">Grupo {GRUPO} · Dominio: {DOMINIO} · QA responsable: <b>Felipe Forte</b></p>
<p class="sub">Versión probada: etiqueta <code>v1.0-final</code> (commit <code>{commit()}</code>) · Documento generado el {date.today().strftime('%d/%m/%Y')}</p>
<p class="sub">Documento: <code>Clase15_Grupo{GRUPO}_{DOMINIO}_Testing.pdf</code> (estructura de ISO/IEC/IEEE 29119-3)</p>
<h2>Contenido</h2>
<ul>{filas}<li>Anexo. Enlaces y evidencia</li></ul>
<div class="nota"><b>Cómo leerlo.</b> Cada entregable es el documento del repositorio, sin cambios de contenido. Donde algo no se pudo
verificar, el documento lo dice. Hay tres pendientes declarados: la declaración de uso de IA de cada integrante (entregable 7), la captura del
Quality Gate de SonarCloud, y confirmar en SonarCloud la corrección del defecto SON-08.</div>
</div>"""


def anexo():
    enlaces = [
        ("Repositorio", REPO),
        ("Tablero de seguimiento (Trello, aceptado por la cátedra en lugar de Jira)", "https://trello.com/b/9RM3cIkR/rabbit"),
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
    li = "".join(f'<li>{html.escape(t)}: <a href="{u}">{u}</a></li>' for t, u in enlaces)
    return f'<div class="seccion"><h1>Anexo. Enlaces y evidencia</h1><ul>{li}</ul></div>'


def main():
    partes = [portada()]
    for n, titulo, docs in ENTREGABLES:
        partes.append(f'<div class="seccion"><p class="sub" style="color:#6b7787;margin:0">Entregable {n}</p>')
        for d in docs:
            partes.append(md_a_html(d))
            if d is not docs[-1]:
                partes.append("<hr/>")
        partes.append("</div>")
    partes.append(anexo())
    cuerpo = "\n".join(partes)
    doc = f'<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Clase15_Grupo{GRUPO}_{DOMINIO}_Testing</title><style>{CSS}</style></head><body>{cuerpo}</body></html>'
    with tempfile.TemporaryDirectory() as tmp:
        ruta_html = os.path.join(tmp, "testing.html")
        open(ruta_html, "w", encoding="utf-8").write(doc)
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={SALIDA}", f"file://{ruta_html}"],
                       check=True, capture_output=True, timeout=240)
    print("PDF:", SALIDA, f"({os.path.getsize(SALIDA)//1024} KB)")


if __name__ == "__main__":
    main()
