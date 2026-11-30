#!/usr/bin/env python3
"""Genera la colección de Postman de la presentación final (Grupo 9):
    docs/pruebas/Rabbit-Presentacion.postman_collection.json
    docs/pruebas/Rabbit-Presentacion.postman_environment.json

Está ordenada como la presentación: 1) la demo de punta a punta (lo que hace el ERP y el cliente), 2) los criterios
de integración y resiliencia (Eje C) y 3) los criterios de seguridad (Eje D) de la cátedra. Cada request trae sus
aserciones. Se corre con el Collection Runner o con Newman:

    newman run docs/pruebas/Rabbit-Presentacion.postman_collection.json -e docs/pruebas/Rabbit-Presentacion.postman_environment.json \
        --insecure --env-var erpClave=... --env-var erp2Clave=... --env-var comercioClave=...

Uso: python3 scripts/demo/generar_coleccion.py   (desde la raíz del repositorio)
"""
import json
import os
import re

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
EXISTENTE = os.path.join(RAIZ, "docs/pruebas/Rabbit.postman_collection.json")
SALIDA = os.path.join(RAIZ, "docs/pruebas/Rabbit-Presentacion.postman_collection.json")
ENTORNO = os.path.join(RAIZ, "docs/pruebas/Rabbit-Presentacion.postman_environment.json")

BASIC_ERP = {"type": "basic", "basic": [{"key": "username", "value": "{{erpUsuario}}", "type": "string"}, {"key": "password", "value": "{{erpClave}}", "type": "string"}]}
BASIC_ERP2 = {"type": "basic", "basic": [{"key": "username", "value": "{{erp2Usuario}}", "type": "string"}, {"key": "password", "value": "{{erp2Clave}}", "type": "string"}]}
BASIC_COMERCIO = {"type": "basic", "basic": [{"key": "username", "value": "{{comercioUsuario}}", "type": "string"}, {"key": "password", "value": "{{comercioClave}}", "type": "string"}]}
SIN_AUTH = {"type": "noauth"}

# Mail de quien recibe en los pedidos de la demo. Con EMAIL_DEMO=... se genera la colección con otra casilla (no se sube al repo).
EMAIL_DEMO = os.environ.get("EMAIL_DEMO", "cliente@correo.test")

CUERPO_PEDIDO = {
    "origen": "STOCK_CONSIGNADO",
    "lineas": [{"idItem": "{{idItem}}", "cantidad": 1}],
    "importe": 2500,
    "medioPago": "PREPAGO",
    "direccionEntrega": "Av. Corrientes 1234, CABA",
    "codigoPostalEntrega": "1043",
    "emailDestinatario": EMAIL_DEMO,
}


def cuerpo_json(**cambios):
    c = dict(CUERPO_PEDIDO)
    c.update(cambios)
    raw = json.dumps(c, indent=2, ensure_ascii=False)
    return re.sub(r'"\{\{(\w+)\}\}"', r"{{\1}}", raw)   # idItem va como número


def evento(tipo, lineas):
    return {"listen": tipo, "script": {"type": "text/javascript", "exec": lineas}}


def req(nombre, metodo, url, auth=None, headers=None, body=None, tests=None, pre=None, desc="", lenguaje="json", sin_redirigir=False):
    r = {"method": metodo, "header": [{"key": k, "value": v} for k, v in (headers or {}).items()], "url": url}
    if body is not None:
        r["body"] = {"mode": "raw", "raw": body, "options": {"raw": {"language": lenguaje}}}
    if auth:
        r["auth"] = auth
    if desc:
        r["description"] = desc
    item = {"name": nombre, "request": r}
    if sin_redirigir:   # para ver el 302 en vez de seguirlo
        item["protocolProfileBehavior"] = {"followRedirects": False}
    ev = []
    if pre:
        ev.append(evento("prerequest", pre))
    if tests:
        ev.append(evento("test", tests))
    if ev:
        item["event"] = ev
    return item


def carpeta(nombre, items, desc=""):
    c = {"name": nombre, "item": items}
    if desc:
        c["description"] = desc
    return c


NUEVA_CLAVE = ['pm.collectionVariables.set("{v}", pm.variables.replaceIn("{{$guid}}"));']

# ---------------------------------------------------------------------------------------------- 0 · preparación
def preparacion():
    return carpeta("0 · Preparación (antes de empezar)", [
        req("0.1 Rabbit responde por HTTPS → 200", "GET", "{{baseUrl}}/login.xhtml", SIN_AUTH, tests=[
            'pm.test("Responde 200", () => pm.response.to.have.status(200));',
            'pm.test("Es la pantalla de ingreso", () => pm.expect(pm.response.text()).to.include("Ingresar"));']),
        req("0.2 El WSDL del banco legado está publicado → 200", "GET", "{{httpUrl}}/BancoLegadoService?wsdl", SIN_AUTH, tests=[
            'pm.test("Responde 200", () => pm.response.to.have.status(200));',
            'pm.test("Define autorizarPago", () => pm.expect(pm.response.text()).to.include("autorizarPago"));']),
        req("0.3 Credenciales del ERP cargadas (demo.erp) → 404, no 401", "GET", "{{baseUrl}}/api/v1/pedidos-externos/99999999", BASIC_ERP, tests=[
            'pm.test("Responde 404: la clave del ERP es correcta (con 401 falta cargar erpClave)", () => pm.response.to.have.status(404));']),
        req("0.4 Credenciales del segundo ERP (demo.erp2) → 404, no 401", "GET", "{{baseUrl}}/api/v1/pedidos-externos/99999999", BASIC_ERP2, tests=[
            'pm.test("Responde 404: la clave de erp2 es correcta (con 401 falta cargar erp2Clave)", () => pm.response.to.have.status(404));']),
        req("0.5 Credenciales del comercio (demo.comercio) → 403, no 401", "GET", "{{baseUrl}}/api/v1/pedidos-externos/99999999", BASIC_COMERCIO, tests=[
            'pm.test("Responde 403: la clave del comercio es correcta pero su rol no es ERP (con 401 falta cargar comercioClave)", () => pm.response.to.have.status(403));']),
    ], "Comprueba que el sistema está arriba y que las tres claves están cargadas. En Postman: Settings → General → apagar «SSL certificate verification» (el certificado de WildFly es autofirmado).")


# ---------------------------------------------------------------------------------------------- 1 · demo
def espera_sincronizado(prefijo, mostrar):
    """Consulta hasta que la cola JMS convierte el alta en pedido. prefijo = nombre de las variables donde guarda el resultado."""
    l = [
        'const n = Number(pm.collectionVariables.get("intentosSync") || 0);',
        'const r = pm.response.json();',
        'if (pm.response.code === 200 && r.resultado !== "Sincronizado" && n < 25) {',
        '  pm.collectionVariables.set("intentosSync", n + 1);',
        '  setTimeout(() => {}, 1000);',
        '  postman.setNextRequest(pm.info.requestName);',
        '} else {',
        '  pm.collectionVariables.unset("intentosSync");',
        '  pm.test("Responde 200", () => pm.response.to.have.status(200));',
        '  pm.test("La cola lo convirtió en pedido: resultado «Sincronizado»", () => pm.expect(r.resultado).to.eql("Sincronizado"));',
        '  pm.test("Trae el código de seguimiento para el cliente", () => pm.expect(r.codigoSeguimiento).to.match(/^RB-/));',
        '  pm.test("Trae ETag para la concurrencia optimista", () => pm.expect(pm.response.headers.get("ETag")).to.be.ok);',
        '  pm.collectionVariables.set("%sCodigo", r.codigoSeguimiento);' % prefijo,
        '  pm.collectionVariables.set("%sEtag", pm.response.headers.get("ETag"));' % prefijo,
        '  pm.collectionVariables.set("%sIdPedido", r.idPedido);' % prefijo,
    ]
    if mostrar:
        l += [
            '  pm.visualizer.set(`<div style="font-family:-apple-system,Segoe UI,sans-serif;padding:24px;line-height:1.5">'
            '<div style="font-size:15px;color:#666">Pedido sincronizado · ahora pasar a la web</div>'
            '<div style="font-size:44px;font-weight:700;letter-spacing:1px;margin:8px 0">{{codigo}}</div>'
            '<div style="font-size:20px">Pedido <b>#{{idPedido}}</b> · estado <b>{{estado}}</b> · promesa {{fecha}}</div>'
            '<ol style="font-size:18px;margin-top:18px"><li>Operador → <b>Pedidos</b> → Confirmar</li><li>Repartidor → <b>Mis entregas</b> → Ya retiré → Entregar</li>'
            '<li>Comercio → <b>Mis pedidos</b></li></ol></div>`, { codigo: r.codigoSeguimiento, idPedido: r.idPedido, estado: r.estadoPedido, fecha: r.fechaPrometida });',
        ]
    l.append('}')
    return l


def demo():
    antes = carpeta("1A · ANTES de la web: el ERP manda la venta y el cliente la sigue", [
        req("1.1 El ERP manda la venta → 201", "POST", "{{baseUrl}}/api/v1/pedidos-externos", BASIC_ERP,
            {"Content-Type": "application/json", "Idempotency-Key": "{{idemDemo}}"}, cuerpo_json(),
            pre=['pm.collectionVariables.set("idemDemo", pm.variables.replaceIn("{{$guid}}"));'],
            tests=['pm.test("Responde 201", () => pm.response.to.have.status(201));',
                   'const r = pm.response.json();',
                   'pm.collectionVariables.set("idExternoDemo", r.idPedidoExterno);',
                   'pm.test("Trae el número del pedido externo", () => pm.expect(r.idPedidoExterno).to.be.a("number"));',
                   'pm.test("Trae Location", () => pm.expect(pm.response.headers.get("Location")).to.include("/api/v1/pedidos-externos/"));',
                   'pm.test("Todavía no es un pedido: resultado «Pendiente» (no espera la reserva de stock)", () => pm.expect(r.resultado).to.eql("Pendiente"));'],
            desc="DECIR: el ERP del comercio manda cada venta a Rabbit por REST. Responde 201 enseguida: no espera la reserva de stock."),
        req("1.2 El ERP reintenta con la MISMA Idempotency-Key → el mismo pedido (idempotencia)", "POST", "{{baseUrl}}/api/v1/pedidos-externos", BASIC_ERP,
            {"Content-Type": "application/json", "Idempotency-Key": "{{idemDemo}}"}, cuerpo_json(),
            tests=['const r = pm.response.json();',
                   'pm.test("Responde 200 o 201", () => pm.expect(pm.response.code).to.be.oneOf([200, 201]));',
                   'pm.test("Es el MISMO pedido: no se duplica", () => pm.expect(r.idPedidoExterno).to.eql(Number(pm.collectionVariables.get("idExternoDemo"))));'],
            desc="DECIR: si la red falla y el ERP reintenta, no se crea un segundo pedido. Clave + huella del cuerpo."),
        req("1.3 El ERP consulta → «Sincronizado» (la cola ya lo procesó) · MOSTRAR EL CÓDIGO", "GET", "{{baseUrl}}/api/v1/pedidos-externos/{{idExternoDemo}}", BASIC_ERP,
            tests=espera_sincronizado("demo", True),
            desc="Se repite solo hasta que el consumidor de la cola crea el pedido (1 o 2 segundos). En la pestaña «Visualize» de la respuesta queda el código RB-… en grande y los tres pasos de la web."),
        req("1.4 Quien recibe sigue su pedido SIN cuenta → 200 y sin datos personales", "GET", "{{baseUrl}}/api/v1/seguimiento/{{demoCodigo}}", SIN_AUTH, tests=[
            'pm.test("Responde 200 sin credenciales", () => pm.response.to.have.status(200));',
            'const t = pm.response.text();',
            'pm.test("Muestra el estado del pedido: PENDIENTE", () => pm.expect(pm.response.json().estado).to.eql("PENDIENTE"));',
            'pm.test("No muestra el email de quien recibe", () => pm.expect(t).to.not.include("%s")' % EMAIL_DEMO + ');',
            'pm.test("No muestra la dirección de entrega", () => pm.expect(t).to.not.include("Corrientes"));'],
            desc="DECIR: el cliente final no tiene cuenta; el seguimiento público muestra solo el estado, nunca datos personales (Ley 25.326)."),
        req("1.5 Consulta condicional con If-None-Match → 304", "GET", "{{baseUrl}}/api/v1/pedidos-externos/{{idExternoDemo}}", BASIC_ERP,
            {"If-None-Match": "{{demoEtag}}"}, tests=['pm.test("Responde 304: nada cambió", () => pm.response.to.have.status(304));'],
            desc="DECIR: ETag. El ERP puede preguntar «¿cambió?» sin bajar todo de nuevo."),
    ], "Se corre con «Run folder». Al terminar queda el pedido en PENDIENTE y la pestaña Visualize del 1.3 muestra el código. Seguir con la parte web del guion y volver a la carpeta 1B.")

    despues = carpeta("1B · DESPUÉS de la web: el ERP y el cliente ven el pedido entregado", [
        req("1.6 El ERP ve el estado final → ENTREGADO", "GET", "{{baseUrl}}/api/v1/pedidos-externos/{{idExternoDemo}}", BASIC_ERP, tests=[
            'const r = pm.response.json();',
            'pm.test("Responde 200", () => pm.response.to.have.status(200));',
            'pm.test("El pedido llegó a ENTREGADO", () => pm.expect(r.estadoPedido).to.eql("ENTREGADO"));',
            'pm.test("El ETag cambió: el ERP se entera de que algo se movió", () => pm.expect(pm.response.headers.get("ETag")).to.not.eql(pm.collectionVariables.get("demoEtag")));'],
            desc="DECIR: el mismo pedido que el ERP mandó hace unos minutos, ahora entregado. Pasó por operador, cobro SOAP, repartidor y comercio."),
        req("1.7 El cliente ve «ENTREGADO» en el seguimiento público", "GET", "{{baseUrl}}/api/v1/seguimiento/{{demoCodigo}}", SIN_AUTH, tests=[
            'const r = pm.response.json();',
            'pm.test("Responde 200", () => pm.response.to.have.status(200));',
            'pm.test("El seguimiento público dice ENTREGADO", () => pm.expect(r.estado).to.eql("ENTREGADO"));',
            'pm.test("Sigue sin datos personales", () => pm.expect(pm.response.text()).to.not.include("%s")' % EMAIL_DEMO + ');']),
        req("1.8 Cancelar un pedido ya entregado → 409 (patrón State)", "POST", "{{baseUrl}}/api/v1/pedidos-externos/{{idExternoDemo}}/cancelacion", BASIC_ERP, tests=[
            'pm.test("Responde 409: una transición inválida no se acepta", () => pm.response.to.have.status(409));',
            'pm.test("Con formato Problem Details", () => pm.expect(pm.response.headers.get("Content-Type")).to.include("application/problem+json"));'],
            desc="DECIR: toda transición inválida del pedido se rechaza con 409; está probado con JUnit parametrizado."),
    ], "Se corre con «Run folder» después de que el repartidor entregó el pedido. Usa el mismo pedido que 1A.")
    return carpeta("1 · DEMO de punta a punta (lo que hace el ERP y el cliente)", [antes, despues],
                   "Orden en vivo: Run folder 1A → parte web (operador, repartidor, comercio) → Run folder 1B.")


# ---------------------------------------------------------------------------------------------- 2 · Eje C
def tomar_del_existente(nombre_prefijo):
    """Copia un request ya probado de la colección que corre el CI."""
    d = json.load(open(EXISTENTE, encoding="utf-8"))

    def buscar(items):
        for it in items:
            if it["name"].startswith(nombre_prefijo):
                return it
            if "item" in it:
                r = buscar(it["item"])
                if r:
                    return r
    it = buscar(d["item"])
    assert it, nombre_prefijo
    return json.loads(json.dumps(it).replace("cliente@correo.test", EMAIL_DEMO))


def eje_c():
    banco_ok = tomar_del_existente("2. autorizarPago (aprobado)")
    banco_ok["name"] = "2.1 SOAP · el banco legado autoriza un pago → 200"
    banco_fault = tomar_del_existente("3. autorizarPago mayor")
    banco_fault["name"] = "2.2 SOAP · Fault de negocio (más de $500.000) → soap:Fault"
    banco_fault["event"] = [evento("test", [
        'pm.test("El banco responde con un Fault SOAP", () => pm.expect(pm.response.code).to.be.oneOf([500, 200]));',
        'pm.test("El Fault es de negocio, con un motivo claro", () => pm.expect(pm.response.text()).to.include("Fault"));',
        'pm.test("No se filtra un stack trace", () => pm.expect(pm.response.text()).to.not.match(/at (com|org|java)\\./));'])]
    cot = tomar_del_existente("1. Cotizar")
    cot["name"] = "2.3 REST · el transportista moderno cotiza → 200"
    mas50 = tomar_del_existente("5. Más de 50 bultos")
    mas50["name"] = "2.4 REST · el transportista rechaza más de 50 bultos → 422"
    A9 = tomar_del_existente("A9 · Concurrencia")
    A9["name"] = "2.5 Concurrencia optimista: ETag, If-None-Match → 304 e If-Match viejo → 412"
    A9["auth"] = BASIC_ERP   # en la colección de regresión la autenticación la heredaba la carpeta padre
    # el paso 2 necesita que la cola ya haya sincronizado el pedido: se le da tiempo antes de consultar
    A9["item"][1].setdefault("event", []).insert(0, evento("prerequest", ["setTimeout(() => {}, 2000);"]))
    return carpeta("2 · Criterios de la cátedra · Eje C · Integración y resiliencia", [
        banco_ok, banco_fault, cot, mas50, A9,
        req("2.6 Idempotencia · misma clave y OTRO cuerpo → 422", "POST", "{{baseUrl}}/api/v1/pedidos-externos", BASIC_ERP,
            {"Content-Type": "application/json", "Idempotency-Key": "{{idemC}}"}, cuerpo_json(importe=9999),
            pre=['const k = pm.variables.replaceIn("{{$guid}}");',
                 'pm.collectionVariables.set("idemC", k);',
                 'const u = pm.variables.get("erpUsuario"), c = pm.variables.get("erpClave");',
                 'pm.sendRequest({ url: pm.variables.get("baseUrl") + "/api/v1/pedidos-externos", method: "POST",',
                 '  header: { "Content-Type": "application/json", "Idempotency-Key": k, Authorization: "Basic " + require("buffer").Buffer.from(u + ":" + c).toString("base64") },',
                 '  body: { mode: "raw", raw: JSON.stringify(%s) } }, () => {});' % json.dumps({**CUERPO_PEDIDO, "lineas": [{"idItem": 101, "cantidad": 1}]}),
                 'setTimeout(() => {}, 800);'],
            tests=['pm.test("Responde 422: la clave ya se usó con otro pedido", () => pm.response.to.have.status(422));',
                   'pm.test("Problem Details", () => pm.expect(pm.response.headers.get("Content-Type")).to.include("application/problem+json"));']),
        req("2.7 Sin Idempotency-Key → 400", "POST", "{{baseUrl}}/api/v1/pedidos-externos", BASIC_ERP,
            {"Content-Type": "application/json"}, cuerpo_json(),
            tests=['pm.test("Responde 400", () => pm.response.to.have.status(400));']),
        req("2.8 Error de formato → 400 en Problem Details con el campo a corregir", "POST", "{{baseUrl}}/api/v1/pedidos-externos", BASIC_ERP,
            {"Content-Type": "application/json", "Idempotency-Key": "{{$guid}}"}, cuerpo_json(direccionEntrega=""),
            tests=['pm.test("Responde 400", () => pm.response.to.have.status(400));',
                   'pm.test("Problem Details (RFC 9457)", () => pm.expect(pm.response.headers.get("Content-Type")).to.include("application/problem+json"));',
                   'pm.test("Dice qué campo corregir", () => pm.expect(pm.response.text()).to.include("direccionEntrega"));']),
        req("2.9 Código postal inválido → 422", "POST", "{{baseUrl}}/api/v1/pedidos-externos", BASIC_ERP,
            {"Content-Type": "application/json", "Idempotency-Key": "{{$guid}}"}, cuerpo_json(codigoPostalEntrega="99999"),
            tests=['pm.test("Responde 422", () => pm.response.to.have.status(422));']),
        req("2.10 Pedido inexistente → 404 en Problem Details", "GET", "{{baseUrl}}/api/v1/pedidos-externos/99999999", BASIC_ERP,
            tests=['pm.test("Responde 404", () => pm.response.to.have.status(404));',
                   'pm.test("Problem Details", () => pm.expect(pm.response.headers.get("Content-Type")).to.include("application/problem+json"));']),
    ], "Qué pasa cuando el otro sistema falla o responde mal: Fault SOAP, límites del transportista, idempotencia, concurrencia optimista (412) y errores con formato único (RFC 9457). Los códigos 409 y 429 están en 1.9 y 3.8.")


# ---------------------------------------------------------------------------------------------- 3 · Eje D
def eje_d():
    return carpeta("3 · Criterios de la cátedra · Eje D · Seguridad", [
        req("3.0 Preparación · el ERP da de alta un pedido para atacar → 201", "POST", "{{baseUrl}}/api/v1/pedidos-externos", BASIC_ERP,
            {"Content-Type": "application/json", "Idempotency-Key": "{{$guid}}"}, cuerpo_json(),
            tests=['pm.test("Responde 201", () => pm.response.to.have.status(201));',
                   'pm.collectionVariables.set("idExternoSeg", pm.response.json().idPedidoExterno);'],
            desc="La carpeta no depende de la 1: crea su propio pedido del ERP demo.erp."),
        req("3.0b Preparación · esperar a que la cola lo sincronice → 200", "GET", "{{baseUrl}}/api/v1/pedidos-externos/{{idExternoSeg}}", BASIC_ERP,
            tests=espera_sincronizado("seg", False)),
        req("3.1 BOLA · el ERP de OTRO comercio consulta mi pedido → 404", "GET", "{{baseUrl}}/api/v1/pedidos-externos/{{idExternoSeg}}", BASIC_ERP2, tests=[
            'pm.test("Responde 404, nunca el dato", () => pm.response.to.have.status(404));',
            'pm.test("No filtra nada del pedido", () => pm.expect(pm.response.text()).to.not.include("Corrientes"));'],
            desc="Usuario A pide un recurso de B cambiando el id → 403 o 404, nunca el dato."),
        req("3.2 BOLA · el ERP de otro comercio intenta CANCELAR mi pedido → 404", "POST", "{{baseUrl}}/api/v1/pedidos-externos/{{idExternoSeg}}/cancelacion", BASIC_ERP2,
            tests=['pm.test("Responde 404", () => pm.response.to.have.status(404));']),
        req("3.3 BFLA · un usuario con rol COMERCIO llama a la API del ERP → 403", "GET", "{{baseUrl}}/api/v1/pedidos-externos/{{idExternoSeg}}", BASIC_COMERCIO,
            tests=['pm.test("Responde 403", () => pm.response.to.have.status(403));']),
        req("3.4 Sin credenciales → 401 con WWW-Authenticate", "GET", "{{baseUrl}}/api/v1/pedidos-externos/{{idExternoSeg}}", SIN_AUTH, tests=[
            'pm.test("Responde 401", () => pm.response.to.have.status(401));',
            'pm.test("Pide autenticación Basic", () => pm.expect(pm.response.headers.get("WWW-Authenticate")).to.include("Basic"));']),
        req("3.5 JWT · un Bearer con alg=none NO autentica → 401 (Rabbit usa sesión y HTTP Basic: ADR-067)", "GET", "{{baseUrl}}/api/v1/pedidos-externos/{{idExternoSeg}}", SIN_AUTH,
            {},
            # el token se arma en tiempo de ejecución (encabezado alg=none + cuerpo + firma vacía): no queda como texto en el repo y gitleaks no lo marca
            pre=['const b64 = (o) => require("buffer").Buffer.from(JSON.stringify(o)).toString("base64").replace(/=+$/, "");',
                 'pm.request.headers.upsert({ key: "Authorization", value: "Bearer " + b64({ alg: "none", typ: "JWT" }) + "." + b64({ sub: "admin", rol: "ADMINISTRADOR" }) + "." });'],
            tests=['pm.test("Responde 401: un token falso no entra", () => pm.response.to.have.status(401));'],
            desc="JWT no aplica (la cátedra aceptó la alternativa). Igual se prueba que un token con firma nula no autentica."),
        req("3.6 Mass assignment · campos prohibidos en el cuerpo se IGNORAN", "POST", "{{baseUrl}}/api/v1/pedidos-externos", BASIC_ERP,
            {"Content-Type": "application/json", "Idempotency-Key": "{{$guid}}"},
            cuerpo_json(idComercio=999999, estadoPedido="ENTREGADO", resultado="Sincronizado", idPedido=1),
            tests=['const r = pm.response.json();',
                   'pm.test("Responde 201", () => pm.response.to.have.status(201));',
                   'pm.test("El estado inventado no se persiste", () => pm.expect(r.estadoPedido === undefined || r.estadoPedido === "PENDIENTE").to.be.true);',
                   'pm.test("El comercio sale de la cuenta, no del cuerpo", () => pm.expect(r.idComercio).to.not.eql(999999));']),
        req("3.7 Inyección SQL y XSS en un campo de texto → se guarda como texto, nunca se ejecuta", "POST", "{{baseUrl}}/api/v1/pedidos-externos", BASIC_ERP,
            {"Content-Type": "application/json", "Idempotency-Key": "{{$guid}}"},
            cuerpo_json(direccionEntrega="'; DROP TABLE pedidos; -- <img src=x onerror=alert(1)>"),
            tests=['pm.test("No responde 500", () => pm.expect(pm.response.code).to.be.below(500));',
                   'pm.test("Se acepta como texto o se rechaza con un error de validación", () => pm.expect(pm.response.code).to.be.oneOf([201, 400, 422]));',
                   'pm.test("Sin stack trace ni detalles internos", () => pm.expect(pm.response.text()).to.not.match(/(Exception|WFLY|at com\\.|SQLState)/));']),
        req("3.8 Fuerza bruta · al 6.º intento fallido → 429 con Retry-After", "GET", "{{baseUrl}}/api/v1/pedidos-externos/1",
            {"type": "basic", "basic": [{"key": "username", "value": "{{usuarioFuerzaBruta}}", "type": "string"}, {"key": "password", "value": "otra-clave", "type": "string"}]},
            pre=['const u = "fuerza-bruta-" + pm.variables.replaceIn("{{$guid}}");',
                 'pm.collectionVariables.set("usuarioFuerzaBruta", u);',
                 'const base = pm.collectionVariables.get("baseUrl");',
                 'const auth = "Basic " + require("buffer").Buffer.from(u + ":mala").toString("base64");',
                 'for (let i = 0; i < 5; i++) {',
                 '  pm.sendRequest({ url: base + "/api/v1/pedidos-externos/1", method: "GET", header: { Authorization: auth } }, () => {});',
                 '}',
                 'setTimeout(() => {}, 1500);'],
            tests=['pm.test("Responde 429", () => pm.response.to.have.status(429));',
                   'pm.test("Trae Retry-After", () => pm.expect(pm.response.headers.get("Retry-After")).to.be.ok);',
                   'pm.test("Problem Details", () => pm.expect(pm.response.headers.get("Content-Type")).to.include("application/problem+json"));'],
            desc="Se usa un usuario inventado para no bloquear la cuenta de la demo. La web bloquea 5 intentos por 15 minutos."),
        req("3.9 XXE · una entidad externa en el canal SOAP se RECHAZA", "POST", "{{httpUrl}}/BancoLegadoService", SIN_AUTH,
            {"Content-Type": "text/xml; charset=utf-8", "SOAPAction": "\"\""},
            '<?xml version="1.0"?>\n<!DOCTYPE foo [ <!ENTITY xxe SYSTEM "file:///etc/passwd"> ]>\n'
            '<soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/" xmlns:x="http://rabbit.example/legado/banco">\n'
            '  <soapenv:Header/>\n  <soapenv:Body>\n    <x:autorizarPago>\n      <referencia>&xxe;</referencia>\n      <importe>100</importe>\n    </x:autorizarPago>\n  </soapenv:Body>\n</soapenv:Envelope>',
            tests=['pm.test("No responde 200", () => pm.expect(pm.response.code).to.not.eql(200));',
                   'pm.test("Nunca devuelve el contenido del archivo", () => pm.expect(pm.response.text()).to.not.include("root:"));'],
            lenguaje="xml", desc="El parser tiene el DTD deshabilitado: la entidad externa no se resuelve."),
        req("3.10 JSON roto → 400 sin detalles internos", "POST", "{{baseUrl}}/api/v1/pedidos-externos", BASIC_ERP,
            {"Content-Type": "application/json", "Idempotency-Key": "{{$guid}}"}, '{ "origen": "STOCK_CONSIGNADO", "lineas": [ ',
            tests=['pm.test("Responde 400", () => pm.response.to.have.status(400));',
                   'pm.test("Sin stack trace ni detalles internos", () => pm.expect(pm.response.text()).to.not.match(/(Exception|WFLY|at com\\.|jakarta|javax)/));']),
        req("3.11 CORS · un origen ajeno NO recibe cabeceras CORS", "GET", "{{baseUrl}}/api/v1/seguimiento/{{segCodigo}}", SIN_AUTH,
            {"Origin": "https://sitio-malicioso.example"},
            tests=['pm.test("No hay comodín con credenciales", () => pm.expect(pm.response.headers.get("Access-Control-Allow-Origin")).to.not.eql("*"));',
                   'pm.test("El origen ajeno no se refleja", () => pm.expect(pm.response.headers.get("Access-Control-Allow-Origin")).to.not.eql("https://sitio-malicioso.example"));']),
        req("3.12 Transporte · por HTTP redirige a HTTPS (302)", "GET", "{{httpUrl}}/login.xhtml", SIN_AUTH, tests=[
            'pm.test("Redirige", () => pm.expect(pm.response.code).to.be.oneOf([301, 302, 307, 308]));',
            'pm.test("A HTTPS", () => pm.expect(pm.response.headers.get("Location")).to.match(/^https:/));'], sin_redirigir=True),
        req("3.13 Cabeceras de seguridad por HTTPS: HSTS, CSP, nosniff y X-Frame-Options", "GET", "{{baseUrl}}/login.xhtml", SIN_AUTH, tests=[
            'pm.test("HSTS", () => pm.expect(pm.response.headers.get("Strict-Transport-Security")).to.be.ok);',
            'pm.test("CSP", () => pm.expect(pm.response.headers.get("Content-Security-Policy")).to.be.ok);',
            'pm.test("X-Content-Type-Options: nosniff", () => pm.expect(pm.response.headers.get("X-Content-Type-Options")).to.eql("nosniff"));',
            'pm.test("X-Frame-Options", () => pm.expect(pm.response.headers.get("X-Frame-Options")).to.be.ok);']),
        req("3.14 Pantalla del personal sin sesión → redirige al login", "GET", "{{baseUrl}}/personal/pedidos.xhtml", SIN_AUTH, tests=[
            'pm.test("Redirige al login (302)", () => pm.response.to.have.status(302));',
            'pm.test("El destino es el login", () => pm.expect(pm.response.headers.get("Location")).to.include("login.xhtml"));'], sin_redirigir=True),
    ], "Las pruebas que la cátedra va a ejecutar en vivo (Clase 11): BOLA, BFLA, JWT, mass assignment, inyección, XXE, fuerza bruta, cabeceras, CORS y TLS. Contraseñas con bcrypt y ZAP se muestran con el informe de seguridad.")


# ---------------------------------------------------------------------------------------------- descripciones
# id del request -> (qué hace, resultado esperado). Se agregan a la descripción de cada request al armar la colección.
TEXTOS = {
    "0.1": ("Abre la pantalla de ingreso de Rabbit por HTTPS.", "200 OK y la página contiene «Ingresar». Confirma que WildFly está arriba."),
    "0.2": ("Pide el WSDL del banco legado (simulador SOAP) por HTTP.", "200 OK y el WSDL define la operación autorizarPago. Confirma que el banco simulado está publicado."),
    "0.3": ("Consulta un pedido inexistente con la cuenta del ERP (demo.erp).", "404. Si da 401, la clave erpClave está mal o vacía; el 404 prueba que se autenticó bien."),
    "0.4": ("Lo mismo con la cuenta del segundo ERP (demo.erp2).", "404. Si da 401, falta cargar erp2Clave."),
    "0.5": ("Lo mismo con la cuenta del comercio (demo.comercio), que no tiene rol de ERP.", "403. Se autenticó pero su rol no puede usar esta API. Si da 401, falta comercioClave."),
    "1.1": ("El ERP del comercio envía una venta nueva con una Idempotency-Key única (se genera sola).", "201 Created, cabecera Location y un idPedidoExterno numérico. El resultado es «Pendiente»: Rabbit respondió sin esperar la reserva de stock, que se hace por la cola."),
    "1.2": ("El ERP reenvía exactamente la misma venta con la misma Idempotency-Key, como haría tras un corte de red.", "El mismo idPedidoExterno que en 1.1. No se crea un segundo pedido."),
    "1.3": ("El ERP consulta el pedido. Se repite solo (hasta 25 veces, 1 s entre intentos) hasta que la cola JMS lo convierte en pedido.", "200 OK, resultado «Sincronizado», codigoSeguimiento RB-…, estadoPedido PENDIENTE y cabecera ETag. En la pestaña Visualize queda el código en grande: es el que se busca en la web."),
    "1.4": ("Quien recibe consulta el seguimiento público con el código RB-…, sin usuario ni clave.", "200 OK con solo codigoSeguimiento, estado (PENDIENTE) y fechaPrometida. No aparece el email ni la dirección."),
    "1.5": ("El ERP vuelve a consultar el pedido mandando el ETag de 1.3 en If-None-Match.", "304 Not Modified, sin cuerpo: el pedido no cambió, no hace falta bajarlo de nuevo."),
    "1.6": ("Después de la parte web, el ERP consulta el mismo pedido.", "200 OK con estadoPedido ENTREGADO y un ETag distinto al de 1.3 (el pedido cambió)."),
    "1.7": ("Después de la parte web, quien recibe consulta de nuevo el seguimiento público.", "200 OK con estado ENTREGADO, siempre sin datos personales."),
    "1.8": ("El ERP intenta cancelar un pedido que ya fue entregado.", "409 Conflict en formato Problem Details (application/problem+json). Una transición de estado inválida se rechaza."),
    "2.1": ("Llama al banco legado por SOAP para autorizar un pago de monto normal.", "200 OK con un código de autorización dentro del sobre SOAP."),
    "2.2": ("Llama al banco legado por SOAP con un monto mayor a $500.000.", "soap:Fault de negocio con un motivo claro y sin stack trace: el banco rechaza el pago."),
    "2.3": ("Pide una cotización al transportista moderno (REST).", "200 OK con precio y plazo de la cotización."),
    "2.4": ("Pide al transportista moderno un envío de más de 50 bultos.", "422: supera el límite del transportista."),
    "2.5": ("Recorre la concurrencia optimista de punta a punta (7 pasos): alta, consulta con ETag, If-None-Match, If-Match viejo, comprobación, If-Match vigente y consulta final.", "201 → 200 con ETag → 304 sin cuerpo → 412 con el ETag actual (no cancela) → 200 sin cambios → 200 cancelado con el ETag vigente → 200 (el ETag viejo ya no da 304)."),
    "2.6": ("Reenvía una venta con una Idempotency-Key ya usada pero con OTRO cuerpo (importe distinto). Antes crea la venta original por su cuenta.", "422 Problem Details: la clave ya se usó con un pedido distinto."),
    "2.7": ("Envía una venta sin la cabecera Idempotency-Key.", "400: la clave es obligatoria."),
    "2.8": ("Envía una venta con la dirección de entrega vacía.", "400 Problem Details (RFC 9457) que nombra el campo a corregir: direccionEntrega."),
    "2.9": ("Envía una venta con un código postal inexistente (99999).", "422: Rabbit no tiene cobertura para ese código postal."),
    "2.10": ("Consulta un pedido que no existe (99999999).", "404 en formato Problem Details."),
    "3.0": ("Preparación del Eje D: el ERP da de alta un pedido propio para usarlo como blanco.", "201 Created. Guarda el idPedidoExterno para los ataques siguientes."),
    "3.0b": ("Preparación: espera (reintenta solo) a que la cola sincronice ese pedido.", "200 OK con resultado «Sincronizado». Guarda el código de seguimiento para 3.11."),
    "3.1": ("BOLA: el ERP de OTRO comercio (demo.erp2) consulta el pedido del ERP demo.erp cambiando solo la cuenta.", "404, nunca el dato. Un comercio no ve pedidos ajenos."),
    "3.2": ("BOLA: el ERP de otro comercio intenta cancelar el pedido ajeno.", "404, y el pedido queda intacto."),
    "3.3": ("BFLA: un usuario con rol COMERCIO llama a la API reservada al ERP.", "403 Forbidden: el rol no alcanza para esa función."),
    "3.4": ("Llama a la API sin credenciales.", "401 con la cabecera WWW-Authenticate: Basic."),
    "3.5": ("Manda un Bearer con un JWT de firma nula (alg=none) pretendiendo ser administrador.", "401: un token falso no autentica. Rabbit usa sesión y HTTP Basic (ADR-067)."),
    "3.6": ("Mass assignment: manda en el cuerpo campos que no debe controlar el cliente (idComercio, estadoPedido, resultado, idPedido).", "201, pero esos campos se ignoran: el comercio sale de la cuenta autenticada y el pedido arranca en su estado normal."),
    "3.7": ("Inyección: guarda en la dirección un SQL (DROP TABLE) y un XSS (onerror).", "Se acepta como texto (201) o se rechaza (400/422), nunca 500, y no se ejecuta nada ni se filtra un error interno."),
    "3.8": ("Fuerza bruta: con un usuario inventado hace 5 intentos fallidos y un 6.º.", "429 Too Many Requests con Retry-After en Problem Details. No se usa la cuenta de la demo para no bloquearla."),
    "3.9": ("XXE: manda al servicio SOAP un XML con una entidad externa que apunta a /etc/passwd.", "Se rechaza (no 200) y la respuesta nunca contiene «root:»: el parser tiene el DTD deshabilitado."),
    "3.10": ("Envía un JSON roto (truncado).", "400 sin stack trace ni nombres de clases internas."),
    "3.11": ("CORS: consulta el seguimiento con Origin de un sitio malicioso.", "La respuesta no trae Access-Control-Allow-Origin con «*» ni refleja el origen ajeno."),
    "3.12": ("Pide la pantalla de ingreso por HTTP sin seguir redirecciones.", "301/302 con Location a https://… : todo el tráfico se fuerza a TLS."),
    "3.13": ("Pide la pantalla de ingreso por HTTPS y mira las cabeceras.", "Presentes: Strict-Transport-Security, Content-Security-Policy, X-Content-Type-Options: nosniff y X-Frame-Options."),
    "3.14": ("Pide una pantalla del personal (Pedidos) sin sesión, sin seguir redirecciones.", "302 hacia login.xhtml: sin sesión no se ve nada."),
}


def agregar_textos(items, textos=None):
    textos = textos or TEXTOS
    for it in items:
        if "item" in it:
            agregar_textos(it["item"], textos)
            k = it["name"].split()[0]
            if k in textos:   # carpeta de varios pasos (2.5): el texto va en la descripción de la carpeta
                it["description"] = "**Qué hace:** %s\n\n**Resultado esperado:** %s\n\n%s" % (textos[k][0], textos[k][1], it.get("description", ""))
            continue
        clave = it["name"].replace("⏸", "").split()[0]
        if clave in textos:
            que, esperado = textos[clave]
            previo = it["request"].get("description", "")
            texto = "**Qué hace:** %s\n\n**Resultado esperado:** %s" % (que, esperado)
            if previo and previo not in texto:
                texto += "\n\n" + previo
            it["request"]["description"] = texto


# ---------------------------------------------------------------------------------------------- versión corta
SALIDA_CORTA = os.path.join(RAIZ, "docs/pruebas/Rabbit-Demo.postman_collection.json")


def _buscar(items, prefijo):
    for it in items:
        if it["name"].split()[0] == prefijo:
            return it
        if "item" in it:
            r = _buscar(it["item"], prefijo)
            if r:
                return r


def _tomar(items, viejo, nuevo, textos, textos_nuevos):
    """Copia un request de la colección completa, le cambia el número y lo apunta al pedido de la demo."""
    it = json.loads(json.dumps(_buscar(items, viejo)).replace("{{idExternoSeg}}", "{{idExternoDemo}}"))
    it["name"] = nuevo + it["name"][len(viejo):]
    textos_nuevos[nuevo] = textos[viejo]
    return it


def coleccion_corta():
    """Solo lo importante para mostrar en vivo: el flujo feliz y unos pocos casos que fallan a propósito."""
    nuevos = {}
    prep, d, c, e = preparacion(), demo(), eje_c(), eje_d()
    todos = [prep, d, c, e]
    t = lambda viejo, nuevo: _tomar(todos, viejo, nuevo, TEXTOS, nuevos)
    antes, despues = d["item"]

    preparacion_c = carpeta("0 · Preparación (antes de empezar)", [
        t("0.1", "0.1"), t("0.3", "0.2"), t("0.4", "0.3"), t("0.5", "0.4")],
        "Comprueba que Rabbit está arriba y que las tres claves están cargadas. Si algo da 401, falta una clave.")
    flujo_antes = carpeta("1A · ANTES de la web: el ERP manda la venta y el cliente la sigue",
                          [t("1.1", "1.1"), t("1.2", "1.2"), t("1.3", "1.3"), t("1.4", "1.4")], antes["description"])
    flujo_despues = carpeta("1B · DESPUÉS de la web: el ERP y el cliente ven el pedido entregado",
                            [t("1.6", "1.5"), t("1.7", "1.6")], despues["description"])
    flujo = carpeta("1 · FLUJO FELIZ de punta a punta", [flujo_antes, flujo_despues],
                    "Orden en vivo: Run folder 1A → parte web (operador, repartidor, comercio) → Run folder 1B.")
    errores = carpeta("2 · Resiliencia: casos que fallan a propósito (se corre después de 1B)", [
        t("2.6", "2.1"), t("1.8", "2.2"), t("3.1", "2.3"), t("3.4", "2.4"), t("3.3", "2.5"), t("2.8", "2.6"), t("2.10", "2.7")],
        "En el orden en que se cuenta: idempotencia con otro cuerpo (422), transición de estado inválida sobre un pedido entregado (409, patrón State), "
        "pedido ajeno (404), sin credenciales (401), rol equivocado (403), formato inválido (400) y pedido inexistente (404).")
    coleccion = armar([preparacion_c, flujo, errores], "Rabbit · Demo en vivo (Grupo 9)",
                      "Versión corta para la demo en vivo: flujo feliz y los casos de error que más dicen.\n\n"
                      "Orden: 0 (preparación) → 1A → parte web (operador, repartidor, comercio) → 1B → 2 (casos que fallan).\n"
                      "Antes de empezar: Settings → General → apagar «SSL certificate verification» (certificado autofirmado).")
    agregar_textos(coleccion["item"], nuevos)
    json.dump(coleccion, open(SALIDA_CORTA, "w", encoding="utf-8"), indent=2, ensure_ascii=False)


# ---------------------------------------------------------------------------------------------- armado
VARIABLES = [
{"key": "baseUrl", "value": "https://localhost:8443/Rabbit"}, {"key": "httpUrl", "value": "http://localhost:8080/Rabbit"},
{"key": "erpUsuario", "value": "demo.erp"}, {"key": "erpClave", "value": ""},
{"key": "erp2Usuario", "value": "demo.erp2"}, {"key": "erp2Clave", "value": ""},
{"key": "comercioUsuario", "value": "demo.comercio"}, {"key": "comercioClave", "value": ""},
{"key": "idItem", "value": "101"},
{"key": "idemDemo", "value": ""}, {"key": "idExternoDemo", "value": ""}, {"key": "demoCodigo", "value": ""},
{"key": "demoEtag", "value": ""}, {"key": "demoIdPedido", "value": ""}, {"key": "idemC", "value": ""},
{"key": "idExternoSeg", "value": ""}, {"key": "segCodigo", "value": ""}, {"key": "segEtag", "value": ""}, {"key": "segIdPedido", "value": ""},
{"key": "usuarioFuerzaBruta", "value": ""},
# variables que usan los requests copiados de la colección de regresión
{"key": "idPuntoPicking", "value": "1"}, {"key": "idempotencyKey", "value": ""}, {"key": "idempotencyKeyEtag", "value": ""},
{"key": "idExternoEtag", "value": ""}, {"key": "etagPedido", "value": ""}, {"key": "etagViejo", "value": ""},
{"key": "codigoAutorizacion", "value": ""}, {"key": "codigoEnvioSimulado", "value": ""},
]

def armar(items, nombre, descripcion):
    return {"info": {"name": nombre, "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json", "description": descripcion},
            "item": items, "variable": json.loads(json.dumps(VARIABLES))}


def main():
    coleccion = {
        "info": {
            "name": "Rabbit · Presentación final (Grupo 9)",
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
            "description": (
                "Colección de la presentación final de Rabbit (TP DA2 · Grupo 9). Está ordenada como la presentación:\n\n"
                "1 · DEMO de punta a punta: 1A (antes de la web: alta idempotente, consulta, seguimiento público) → parte web → 1B (después de la web: estado final y 409).\n"
                "2 · Criterios de la cátedra · Eje C: integración y resiliencia.\n"
                "3 · Criterios de la cátedra · Eje D: seguridad.\n\n"
                "ANTES DE EMPEZAR\n"
                "1. Settings → General → apagar «SSL certificate verification» (certificado autofirmado).\n"
                "2. Importar también el entorno Rabbit-Presentacion y completar erpClave, erp2Clave y comercioClave (la DEMO_PASSWORD del .env).\n"
                "3. Con la base limpia del compose (docker compose up) no hay que cambiar nada más: idItem 101 es «Yerba mate 1 kg» del Almacén Demo 1.\n\n"
                "Se corre con el Collection Runner o con Newman (ver el encabezado de scripts/demo/generar_coleccion.py). "
                "La colección completa de regresión que corre el CI es docs/pruebas/Rabbit.postman_collection.json."
            ),
        },
        "item": [preparacion(), demo(), eje_c(), eje_d()],
        "variable": VARIABLES,
    }
    coleccion_corta()
    agregar_textos(coleccion["item"])
    json.dump(coleccion, open(SALIDA, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    entorno = {
        "id": "rabbit-presentacion-env", "name": "Rabbit · Presentación (local con Docker)", "_postman_variable_scope": "environment",
        "values": [
            {"key": "baseUrl", "value": "https://localhost:8443/Rabbit", "enabled": True}, {"key": "httpUrl", "value": "http://localhost:8080/Rabbit", "enabled": True},
            {"key": "erpUsuario", "value": "demo.erp", "enabled": True}, {"key": "erpClave", "value": "", "type": "secret", "enabled": True},
            {"key": "erp2Usuario", "value": "demo.erp2", "enabled": True}, {"key": "erp2Clave", "value": "", "type": "secret", "enabled": True},
            {"key": "comercioUsuario", "value": "demo.comercio", "enabled": True}, {"key": "comercioClave", "value": "", "type": "secret", "enabled": True},
            {"key": "idItem", "value": "101", "enabled": True},
        ],
    }
    json.dump(entorno, open(ENTORNO, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    n = sum(1 for _ in re.finditer(r'"request"', json.dumps(coleccion)))
    print(f"Colección: {SALIDA}\nEntorno:   {ENTORNO}\nRequests:  {n}\nCorta:     {SALIDA_CORTA}")


if __name__ == "__main__":
    main()
