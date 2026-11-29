#!/usr/bin/env bash
# Prueba de resiliencia del broker con un broker real (criterio del Eje C: «se apaga el broker y no se pierden mensajes»).
#
# Reproduce la prueba manual del 08/11/2026 (ADR-063): hace que el tópico `topico.pedidos.estado` rechace los envíos
# (se pausan sus tres suscripciones y se le pone un límite de 1 byte con política FAIL), da de alta pedidos por la API
# del ERP y comprueba que:
#   1. los pedidos se crean igual (201) y sus avisos quedan PENDIENTES en la bandeja de salida, con los reintentos contados;
#   2. al restaurar el tópico, el timer de la bandeja los publica solos y no se pierde ninguno;
#   3. cada aviso publicado llega a las suscripciones (se generan las notificaciones).
#
# Uso (con el sistema levantado con `docker compose up`, desde la raíz del repositorio):
#     scripts/testing/resiliencia-broker.sh
# Necesita el `.env` del compose (DB_USER, DB_NAME, DEMO_PASSWORD) y que existan los contenedores `db` y `wildfly`.
# Deja datos de prueba (pedidos del ERP «res@demo.test»): después conviene reiniciar con `docker compose down -v`.
set -uo pipefail
cd "$(dirname "$0")/../.."
set -a; . ./.env; set +a

BASE="${BASE:-https://localhost:8443/Rabbit}"
PEDIDOS="${PEDIDOS:-4}"
DB="docker compose exec -T db psql -U ${DB_USER} -d ${DB_NAME} -tAc"
cli() { docker compose exec -T wildfly /opt/jboss/wildfly/bin/jboss-cli.sh --connect "--command=$1"; }
DIRECCION="jms.topic.topico.pedidos.estado"
SUSCRIPCIONES=(rabbit-destinatarios.destinatarios-estados-pedido rabbit-notificaciones.notificaciones-estados-pedido rabbit-pagos.pagos-estados-pedido)
FALLOS=0

paso()  { printf '\n== %s\n' "$*"; }
ok()    { printf '   OK   %s\n' "$*"; }
falla() { printf '   FALLA %s\n' "$*"; FALLOS=$((FALLOS + 1)); }
sql()   { $DB "$1" | tr -d '[:space:]'; }

restaurar() {  # se ejecuta siempre, también si el script se corta
  cli "/subsystem=messaging-activemq/server=default/address-setting=${DIRECCION}:remove" >/dev/null 2>&1
  for s in "${SUSCRIPCIONES[@]}"; do
    cli "/subsystem=messaging-activemq/server=default/runtime-queue=${s}:resume" >/dev/null 2>&1
  done
}
trap restaurar EXIT

ITEM=$(sql "SELECT i.id FROM items_inventario i JOIN comercios c ON c.id=i.idcomercio WHERE c.nombre='Almacén Demo 1' AND i.producto='Yerba mate 1 kg'")
[ -n "$ITEM" ] || { echo "No se encontró el stock de la semilla (¿está levantado el compose?)"; exit 2; }

alta() {
  curl -sk -u "demo.erp:${DEMO_PASSWORD}" -H "Idempotency-Key: res-$(date +%s%N)" -H 'Content-Type: application/json' \
    -d "{\"origen\":\"STOCK_CONSIGNADO\",\"lineas\":[{\"idItem\":${ITEM},\"cantidad\":1}],\"importe\":2500,\"medioPago\":\"CONTRA_ENTREGA\",\"direccionEntrega\":\"Av. Corrientes 1234, CABA\",\"codigoPostalEntrega\":\"1043\",\"emailDestinatario\":\"res@demo.test\"}" \
    -o /dev/null -w '%{http_code}' "${BASE}/api/v1/pedidos-externos"
}

paso "Estado inicial"
EV0=$(sql "SELECT count(*) FROM eventos_estado_pedido"); NO0=$(sql "SELECT count(*) FROM notificaciones")
echo "   avisos en la bandeja: ${EV0}; notificaciones: ${NO0}"

paso "1. Se hace que el tópico rechace los envíos y se dan de alta ${PEDIDOS} pedidos"
for s in "${SUSCRIPCIONES[@]}"; do cli "/subsystem=messaging-activemq/server=default/runtime-queue=${s}:pause" >/dev/null; done
cli "/subsystem=messaging-activemq/server=default/address-setting=${DIRECCION}:add(max-size-bytes=1,address-full-policy=FAIL)" >/dev/null
CREADOS=0
for _ in $(seq "$PEDIDOS"); do [ "$(alta)" = "201" ] && CREADOS=$((CREADOS + 1)); sleep 2; done
sleep 20
[ "$CREADOS" -eq "$PEDIDOS" ] && ok "los ${PEDIDOS} pedidos se crearon igual (201), con el broker rechazando" || falla "solo ${CREADOS} de ${PEDIDOS} pedidos devolvieron 201"
NUEVOS=$(( $(sql "SELECT count(*) FROM eventos_estado_pedido") - EV0 ))
PEND=$(sql "SELECT count(*) FROM eventos_estado_pedido WHERE publicadoen IS NULL")
FALLIDOS=$(sql "SELECT coalesce(sum(intentosfallidos),0) FROM eventos_estado_pedido WHERE publicadoen IS NULL")
echo "   avisos nuevos: ${NUEVOS}; pendientes: ${PEND}; reintentos fallidos contados: ${FALLIDOS}"
[ "$PEND" -ge 1 ] && ok "hay avisos pendientes en la bandeja (no se perdieron)" || falla "no quedó ningún aviso pendiente: el límite no hizo fallar el envío"
[ "$FALLIDOS" -ge 1 ] && ok "los reintentos fallidos están contados" || falla "no se contaron reintentos fallidos"

paso "2. Se restaura el tópico y se espera al timer de la bandeja (cada 15 s)"
restaurar
for _ in $(seq 24); do
  PEND=$(sql "SELECT count(*) FROM eventos_estado_pedido WHERE publicadoen IS NULL"); [ "$PEND" = "0" ] && break; sleep 5
done
[ "$PEND" = "0" ] && ok "todos los avisos pendientes se publicaron solos" || falla "siguen ${PEND} avisos sin publicar"
TOTAL=$(sql "SELECT count(*) FROM eventos_estado_pedido")
[ "$TOTAL" -ge $((EV0 + PEDIDOS)) ] && ok "hay al menos un aviso por pedido nuevo (${TOTAL} en total)" || falla "faltan avisos: ${TOTAL} < $((EV0 + PEDIDOS))"

paso "3. Los avisos llegaron a las suscripciones"
sleep 10
NO1=$(sql "SELECT count(*) FROM notificaciones")
[ "$NO1" -gt "$NO0" ] && ok "se generaron $((NO1 - NO0)) notificaciones nuevas" || falla "no se generó ninguna notificación"

paso "Resultado"
if [ "$FALLOS" -eq 0 ]; then echo "   PASA: con el broker rechazando no se perdió ningún aviso y salieron solos al restaurarlo."; exit 0; fi
echo "   FALLA: ${FALLOS} comprobación(es) no se cumplieron."; exit 1
