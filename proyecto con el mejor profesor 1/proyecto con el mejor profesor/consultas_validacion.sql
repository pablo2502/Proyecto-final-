-- =============================================================================
-- CONSULTAS DE VALIDACIÓN — Proyecto BD clientes / planes / inscripciones
-- Objetivo del documento: validar creación y funcionamiento mediante consultas.
-- Uso: sqlite3 database.db < consultas_validacion.sql
-- =============================================================================
.headers on
.mode column

-- 1) Conteos mínimos académicos (≥20 clientes, ≥20 inscripciones, ≥5 planes)
SELECT
  (SELECT COUNT(*) FROM clientes) AS clientes,
  (SELECT COUNT(*) FROM inscripciones) AS inscripciones,
  (SELECT COUNT(*) FROM planes) AS planes;

-- 2) RF4 — Planes por estado
SELECT estado, COUNT(*) AS cantidad
FROM planes
GROUP BY estado
ORDER BY estado;

-- 3) RF2 — Muestra de planes
SELECT id, nombre, printf('%.2f', precio) AS precio, duracion, estado
FROM planes
ORDER BY id;

-- 4) RF3 + integridad — Inscripciones recientes (deben existir cliente y plan)
SELECT i.id, c.nombre || ' ' || c.apellido AS cliente, p.nombre AS plan, i.fecha_registro
FROM inscripciones i
JOIN clientes c ON c.id = i.cliente_id
JOIN planes p ON p.id = i.plan_id
ORDER BY i.id DESC
LIMIT 15;

-- 5) RNF4 — Auditoría reciente
SELECT a.id, a.evento, u.username, a.inscripcion_id, a.fecha_auditoria
FROM auditoria a
JOIN usuarios u ON u.id = a.usuario_id
ORDER BY a.fecha_auditoria DESC
LIMIT 10;

-- 6) RNF6 — Integridad referencial (resultado vacío = sin violaciones)
PRAGMA foreign_key_check;
