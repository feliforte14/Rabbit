#!/bin/sh
# Deja un stock creíble para la presentación sobre la base ya sembrada (docker compose up).
# No toca docker/semilla: ahí el «Producto de carga» (1.000.000 u.) lo usa la prueba de carga k6 del CI.
# Uso (desde la raíz): sh scripts/demo/stock-realista.sh
set -e
set -a; . ./.env; set +a
docker compose exec -T db psql -U "$DB_USER" -d "$DB_NAME" -v ON_ERROR_STOP=1 <<'SQL'
UPDATE items_inventario SET cantidaddisponible = 60 WHERE producto = 'Yerba mate 1 kg';
UPDATE items_inventario SET cantidaddisponible = 24 WHERE producto = 'Caja de zapatillas';
UPDATE items_inventario SET cantidaddisponible = 45 WHERE producto = 'Café molido 500 g';
DELETE FROM items_inventario WHERE producto = 'Producto de carga'
  AND NOT EXISTS (SELECT 1 FROM reservas_stock r WHERE r.item_id = items_inventario.id);
SELECT i.id, c.nombre AS comercio, i.producto, i.cantidaddisponible AS stock FROM items_inventario i JOIN comercios c ON c.id = i.idcomercio ORDER BY i.id;
SQL
