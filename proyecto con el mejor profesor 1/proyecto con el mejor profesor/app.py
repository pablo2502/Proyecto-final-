from __future__ import annotations

import datetime
import hashlib
import hmac
import os
import sqlite3
import subprocess
import sys
import threading
import time
from functools import wraps

from flask import (
    Flask,
    Response,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from export_backup import dump_sql_text

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(APP_DIR, "database.db")
AUTOMATION_SCRIPT = os.path.join(APP_DIR, "automation_login.py")
# Segundos de espera antes de abrir el navegador (el servidor ya debe escuchar).
AUTOMATION_START_DELAY = float(os.environ.get("AUTOMATION_LOGIN_DELAY", "10"))

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or "desarrollo-cambiar-en-produccion"
# RNF7 ISO 27001: gestión de sesiones; cierre por inactividad.
SESSION_INACTIVITY_SECONDS = int(os.environ.get("SESSION_INACTIVITY_SECONDS", "1800"))

# Catálogo de permisos (RBAC). El rol en USUARIO define el conjunto vía rol_permiso.
PERMISOS_CATALOGO: list[tuple[str, str]] = [
    ("clientes.ver_completo", "Ver ficha completa de clientes (dirección, correos, teléfonos)"),
    ("clientes.crear", "Crear clientes"),
    ("clientes.editar", "Editar clientes"),
    ("clientes.eliminar", "Eliminar clientes"),
    ("planes.ver_todos", "Ver catálogo completo de planes (activos e inactivos)"),
    ("planes.administrar", "Crear planes y cambiar estado activo/inactivo"),
    ("inscripciones.crear", "Registrar inscripciones cliente-plan"),
    ("usuarios.administrar", "Dar de alta usuarios y asignar rol"),
    ("administracion.panel", "Acceder al panel de administración"),
    ("auditoria.consultar", "Consultar eventos de auditoría"),
    ("sistema.validacion_sql", "Ejecutar validación por consultas SQL"),
    ("sistema.respaldar_bd", "Generar copia de seguridad SQL de la base (RNF5)"),
]

ADMIN_PERMS_ALL = [c for c, _ in PERMISOS_CATALOGO]
VENDEDOR_PERMS = ["inscripciones.crear"]


def permisos_list_for_rol(conn: sqlite3.Connection, rol: str) -> list[str]:
    rows = conn.execute(
        """
        SELECT p.codigo
        FROM permiso p
        INNER JOIN rol_permiso rp ON rp.permiso_id = p.id
        WHERE rp.rol = ?
        ORDER BY p.codigo
        """,
        (rol,),
    ).fetchall()
    if rows:
        return [r["codigo"] for r in rows]
    if rol == "admin":
        return list(ADMIN_PERMS_ALL)
    if rol == "vendedor":
        return list(VENDEDOR_PERMS)
    return []


@app.context_processor
def inject_rbac():
    perms = session.get("permisos") or []

    def has_perm(codigo: str) -> bool:
        return codigo in perms

    return {"has_perm": has_perm, "session_permisos": perms}


@app.before_request
def enforce_session_inactivity():
    if request.endpoint is None or request.endpoint == "static" or request.endpoint == "login":
        return
    if "user_id" not in session:
        return
    now = int(time.time())
    last = session.get("_activity_ts")
    if last is not None and (now - last) > SESSION_INACTIVITY_SECONDS:
        session.clear()
        flash("Sesión cerrada por inactividad (gestión de sesiones / ISO 27001).", "error")
        return redirect(url_for("login"))
    session["_activity_ts"] = now
    if session.get("user_id") and not session.get("permisos"):
        conn = get_db()
        row = conn.execute(
            "SELECT rol FROM usuarios WHERE id = ?", (session["user_id"],)
        ).fetchone()
        if row:
            session["permisos"] = permisos_list_for_rol(conn, row["rol"])
        conn.close()


def sha256_hash(text: str) -> str:
    """RNF3: hash tipo SHA-2 (equivalente a SHA2() del gestor SQL)."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def validate_password_plain(password: str) -> str | None:
    """
    RNF1: mínimo 5 caracteres; se permiten caracteres especiales (sin restricción UTF-8).
    Devuelve mensaje de error o None si es válida.
    """
    if len(password) < 5:
        return "La contraseña debe tener al menos 5 caracteres."
    try:
        password.encode("utf-8")
    except UnicodeEncodeError:
        return "La contraseña contiene caracteres no válidos."
    return None


def validate_cliente_contactos(
    telefono1: str,
    telefono2: str,
    correo1: str,
    correo2: str,
) -> str | None:
    """
    RF1: al menos dos teléfonos y al menos dos correos por cliente.
    """
    if not telefono1.strip() or not telefono2.strip():
        return "Debes indicar dos teléfonos (teléfono 1 y teléfono 2)."
    if not correo1.strip() or not correo2.strip():
        return "Debes indicar dos correos electrónicos."
    return None


def _ensure_minimum_counts(cur: sqlite3.Cursor) -> None:
    """
    Objetivo específico del documento: ≥5 planes, ≥20 clientes, ≥20 inscripciones.
    Completa datos si la base existía parcialmente poblada.
    """
    while cur.execute("SELECT COUNT(*) AS c FROM planes").fetchone()["c"] < 5:
        i = cur.execute("SELECT COUNT(*) AS c FROM planes").fetchone()["c"] + 1
        cur.execute(
            """
            INSERT INTO planes(nombre, precio, duracion, estado)
            VALUES (?,?,?,'ACTIVO')
            """,
            (f"Plan Complemento {i}", float(15 + i * 7), f"{i * 3} semanas"),
        )

    while cur.execute("SELECT COUNT(*) AS c FROM clientes").fetchone()["c"] < 20:
        n = cur.execute("SELECT COUNT(*) AS c FROM clientes").fetchone()["c"] + 1
        cur.execute(
            """
            INSERT INTO clientes(nombre, apellido, direccion, telefono1, telefono2, correo1, correo2)
            VALUES (?,?,?,?,?,?,?)
            """,
            (
                f"Cliente{n}",
                f"Apellido{n}",
                f"Calle demo {n} #{n}-10",
                f"300{n:06d}",
                f"310{n:06d}",
                f"cliente{n}@demo-validacion.com",
                f"cliente{n}.secundario@demo-validacion.com",
            ),
        )

    client_ids = [r["id"] for r in cur.execute("SELECT id FROM clientes ORDER BY id").fetchall()]
    plan_ids = [r["id"] for r in cur.execute("SELECT id FROM planes ORDER BY id").fetchall()]
    u_admin = cur.execute("SELECT id FROM usuarios WHERE username='admin' LIMIT 1").fetchone()
    u_vend = cur.execute("SELECT id FROM usuarios WHERE username='vendedor' LIMIT 1").fetchone()
    if not client_ids or not plan_ids or not u_admin or not u_vend:
        return

    while cur.execute("SELECT COUNT(*) AS c FROM inscripciones").fetchone()["c"] < 20:
        n = cur.execute("SELECT COUNT(*) AS c FROM inscripciones").fetchone()["c"]
        cliente_id = client_ids[n % len(client_ids)]
        plan_id = plan_ids[n % len(plan_ids)]
        usuario_id = u_vend["id"] if n % 2 == 0 else u_admin["id"]
        cur.execute(
            """
            INSERT INTO inscripciones(cliente_id, plan_id, usuario_id)
            VALUES (?,?,?)
            """,
            (cliente_id, plan_id, usuario_id),
        )


def get_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=10.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    # RNF7: evitar bloqueos indefinidos ante concurrencia ligera (SQLite).
    conn.execute("PRAGMA busy_timeout = 10000;")
    return conn


def init_db() -> None:
    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS usuarios(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            rol TEXT NOT NULL,
            failed_attempts INTEGER NOT NULL DEFAULT 0,
            locked_until TEXT
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS permiso(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT NOT NULL UNIQUE,
            descripcion TEXT NOT NULL
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS rol_permiso(
            rol TEXT NOT NULL,
            permiso_id INTEGER NOT NULL,
            PRIMARY KEY (rol, permiso_id),
            FOREIGN KEY (permiso_id) REFERENCES permiso(id) ON DELETE CASCADE
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS clientes(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            apellido TEXT NOT NULL,
            direccion TEXT NOT NULL,
            telefono1 TEXT NOT NULL,
            telefono2 TEXT,
            correo1 TEXT NOT NULL,
            correo2 TEXT
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS planes(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            precio REAL NOT NULL,
            duracion TEXT NOT NULL,
            estado TEXT NOT NULL DEFAULT 'ACTIVO',
            CHECK (estado IN ('ACTIVO','INACTIVO'))
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS inscripciones(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id INTEGER NOT NULL,
            plan_id INTEGER NOT NULL,
            usuario_id INTEGER NOT NULL,
            fecha_registro TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
            FOREIGN KEY(cliente_id) REFERENCES clientes(id) ON DELETE RESTRICT,
            FOREIGN KEY(plan_id) REFERENCES planes(id) ON DELETE RESTRICT,
            FOREIGN KEY(usuario_id) REFERENCES usuarios(id) ON DELETE RESTRICT
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS auditoria(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            evento TEXT NOT NULL,
            usuario_id INTEGER NOT NULL,
            inscripcion_id INTEGER NOT NULL,
            fecha_auditoria TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
            FOREIGN KEY(usuario_id) REFERENCES usuarios(id) ON DELETE RESTRICT,
            FOREIGN KEY(inscripcion_id) REFERENCES inscripciones(id) ON DELETE RESTRICT
        )
        """
    )

    cur.execute(
        """
        CREATE TRIGGER IF NOT EXISTS tr_inscripcion_auditoria
        AFTER INSERT ON inscripciones
        BEGIN
            INSERT INTO auditoria(evento, usuario_id, inscripcion_id, fecha_auditoria)
            VALUES ('INSCRIPCION_CREADA', NEW.usuario_id, NEW.id, CURRENT_TIMESTAMP);
        END;
        """
    )

    # RNF4 ISO 27001: fechas de auditoría no modificables por capa de aplicación;
    # refuerzo en BD para integridad.
    cur.execute(
        """
        CREATE TRIGGER IF NOT EXISTS tr_inscripcion_fecha_inmutable
        BEFORE UPDATE ON inscripciones
        FOR EACH ROW
        WHEN NEW.fecha_registro != OLD.fecha_registro
        BEGIN
            SELECT RAISE(ABORT, 'fecha_registro no puede alterarse (auditoría)');
        END;
        """
    )
    cur.execute(
        """
        CREATE TRIGGER IF NOT EXISTS tr_auditoria_fecha_inmutable
        BEFORE UPDATE ON auditoria
        FOR EACH ROW
        WHEN NEW.fecha_auditoria != OLD.fecha_auditoria
        BEGIN
            SELECT RAISE(ABORT, 'fecha_auditoria no puede alterarse');
        END;
        """
    )

    cur.execute(
        "CREATE INDEX IF NOT EXISTS idx_inscripciones_cliente ON inscripciones(cliente_id)"
    )
    cur.execute("CREATE INDEX IF NOT EXISTS idx_inscripciones_plan ON inscripciones(plan_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_inscripciones_fecha ON inscripciones(fecha_registro)")

    # RF1: asegurar segundo correo y segundo teléfono en datos heredados.
    cur.execute(
        """
        UPDATE clientes
        SET correo2 = correo1 || '.secundario'
        WHERE correo2 IS NULL OR TRIM(COALESCE(correo2, '')) = ''
        """
    )
    cur.execute(
        """
        UPDATE clientes
        SET telefono2 = '310' || printf('%05d', id)
        WHERE telefono2 IS NULL OR TRIM(COALESCE(telefono2, '')) = ''
        """
    )

    conn.commit()

    _seed_rbac(cur)

    # Usuarios demo (misma lógica de roles que el diagrama ER). INSERT OR IGNORE no pisa cuentas existentes.
    demo_users = [
        ("admin", sha256_hash("Admin#2026"), "admin"),
        ("vendedor", sha256_hash("Vendedor#2026"), "vendedor"),
        ("vendedor2", sha256_hash("Ventas#2026"), "vendedor"),
    ]
    for username, ph, rol_u in demo_users:
        cur.execute(
            "INSERT OR IGNORE INTO usuarios(username, password_hash, rol) VALUES (?,?,?)",
            (username, ph, rol_u),
        )

    plan_count = cur.execute("SELECT COUNT(*) AS c FROM planes").fetchone()["c"]
    if plan_count == 0:
        plans = [
            ("Plan Básico", 49.99, "4 semanas", "ACTIVO"),
            ("Plan Intermedio", 79.99, "8 semanas", "ACTIVO"),
            ("Plan Avanzado", 119.99, "12 semanas", "ACTIVO"),
            ("Plan Express", 29.99, "2 semanas", "ACTIVO"),
            ("Plan Inactivo", 999.0, "16 semanas", "INACTIVO"),
        ]
        cur.executemany(
            """
            INSERT INTO planes(nombre, precio, duracion, estado)
            VALUES (?,?,?,?)
            """,
            plans,
        )

    cliente_count = cur.execute("SELECT COUNT(*) AS c FROM clientes").fetchone()["c"]
    if cliente_count == 0:
        # 20 clientes de ejemplo
        nombres = ["Juan", "Laura", "Carlos", "María", "Andrés", "Sofía", "Pedro", "Valentina"]
        apellidos = ["Gómez", "Pérez", "Rodríguez", "Sánchez", "Ramírez", "Torres", "Flores", "Díaz"]
        direcciones = [
            "Calle 1 #10-20",
            "Carrera 5 #20-10",
            "Avenida Central 123",
            "Sector Norte Casa 7",
            "Manzana 3 Lote 9",
            "Barrio San José",
        ]
        for i in range(1, 21):
            nombre = nombres[(i - 1) % len(nombres)]
            apellido = apellidos[(i - 1) % len(apellidos)]
            direccion = direcciones[(i - 1) % len(direcciones)]
            telefono1 = f"300{i:04d}"
            telefono2 = f"310{i:04d}"
            correo1 = f"{nombre.lower()}.{apellido.lower()}{i}@correo.com"
            correo2 = f"{nombre.lower()}{i}@correo2.com"
            cur.execute(
                """
                INSERT INTO clientes(nombre, apellido, direccion, telefono1, telefono2, correo1, correo2)
                VALUES (?,?,?,?,?,?,?)
                """,
                (nombre, apellido, direccion, telefono1, telefono2, correo1, correo2),
            )

    insc_count = cur.execute("SELECT COUNT(*) AS c FROM inscripciones").fetchone()["c"]
    if insc_count == 0:
        # 20 inscripciones (mínimo requerido)
        client_ids = [r["id"] for r in cur.execute("SELECT id FROM clientes ORDER BY id").fetchall()]
        plan_ids = [r["id"] for r in cur.execute("SELECT id FROM planes ORDER BY id").fetchall()]
        usuario_admin_id = cur.execute(
            "SELECT id FROM usuarios WHERE username='admin'"
        ).fetchone()["id"]
        usuario_vendedor_id = cur.execute(
            "SELECT id FROM usuarios WHERE username='vendedor'"
        ).fetchone()["id"]

        # Alternar admin/vendedor como quién creó la inscripción
        for i in range(1, 21):
            cliente_id = client_ids[(i - 1) % len(client_ids)]
            plan_id = plan_ids[(i - 1) % len(plan_ids)]
            usuario_id = usuario_vendedor_id if i % 2 == 0 else usuario_admin_id
            cur.execute(
                """
                INSERT INTO inscripciones(cliente_id, plan_id, usuario_id)
                VALUES (?,?,?)
                """,
                (cliente_id, plan_id, usuario_id),
            )

    _ensure_minimum_counts(cur)
    conn.commit()
    conn.close()


def _seed_rbac(cur: sqlite3.Cursor) -> None:
    """Puebla catálogo de permisos y matriz rol ↔ permiso (diagrama ER + RNF2)."""
    for codigo, descripcion in PERMISOS_CATALOGO:
        cur.execute(
            "INSERT OR IGNORE INTO permiso(codigo, descripcion) VALUES (?, ?)",
            (codigo, descripcion),
        )

    def pid(codigo: str) -> int:
        row = cur.execute("SELECT id FROM permiso WHERE codigo = ?", (codigo,)).fetchone()
        assert row is not None
        return int(row["id"])

    for codigo in ADMIN_PERMS_ALL:
        cur.execute(
            "INSERT OR IGNORE INTO rol_permiso(rol, permiso_id) VALUES ('admin', ?)",
            (pid(codigo),),
        )
    for codigo in VENDEDOR_PERMS:
        cur.execute(
            "INSERT OR IGNORE INTO rol_permiso(rol, permiso_id) VALUES ('vendedor', ?)",
            (pid(codigo),),
        )


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)

    return decorated


def permission_required(codigo: str):
    """RNF2: acceso por permiso explícito (matriz rol_permiso en BD)."""

    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if "user_id" not in session:
                return redirect(url_for("login"))
            perms = session.get("permisos") or []
            if codigo not in perms:
                flash("No tienes permiso para esta acción (RBAC / ISO 27001).", "error")
                return redirect(url_for("index"))
            return f(*args, **kwargs)

        return decorated

    return decorator


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = request.form.get("password") or ""

        pwd_err = validate_password_plain(password)
        if pwd_err:
            flash(pwd_err, "error")
            return render_template("login.html")

        conn = get_db()
        user = conn.execute("SELECT * FROM usuarios WHERE username=?", (username,)).fetchone()

        if not user:
            conn.close()
            flash("Credenciales incorrectas.", "error")
            return render_template("login.html")

        locked_until = user["locked_until"]
        if locked_until:
            try:
                dt_locked = datetime.datetime.fromisoformat(locked_until)
            except ValueError:
                dt_locked = None
            if dt_locked and dt_locked > datetime.datetime.utcnow():
                conn.close()
                flash("Cuenta bloqueada por intentos fallidos. Intenta después.", "error")
                return render_template("login.html")

        password_hash = sha256_hash(password)
        if hmac.compare_digest(password_hash, user["password_hash"]):
            permisos = permisos_list_for_rol(conn, user["rol"])
            conn.execute(
                """
                UPDATE usuarios
                SET failed_attempts = 0, locked_until = NULL
                WHERE id = ?
                """,
                (user["id"],),
            )
            conn.commit()
            conn.close()

            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["rol"] = user["rol"]
            session["permisos"] = permisos
            session["_activity_ts"] = int(time.time())

            return redirect(url_for("index"))

        # RNF1: bloqueo tras 5 intentos fallidos consecutivos.
        new_failed = int(user["failed_attempts"]) + 1
        locked_until_value = None
        if new_failed >= 5:
            locked_until_value = (
                datetime.datetime.utcnow() + datetime.timedelta(minutes=30)
            ).isoformat()

        conn.execute(
            """
            UPDATE usuarios
            SET failed_attempts = ?, locked_until = ?
            WHERE id = ?
            """,
            (new_failed, locked_until_value, user["id"]),
        )
        conn.commit()
        conn.close()

        flash("Credenciales incorrectas.", "error")
        return render_template("login.html")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/", methods=["GET"])
@login_required
def index():
    conn = get_db()
    perms = permisos_list_for_rol(conn, session.get("rol") or "")

    # ISO 27001 A.9: mínimo privilegio — sin clientes.ver_completo no hay PII ni columna "creado por".
    if "clientes.ver_completo" in perms:
        clientes = conn.execute("SELECT * FROM clientes ORDER BY id DESC").fetchall()
        planes = conn.execute("SELECT * FROM planes ORDER BY id DESC").fetchall()
        inscripciones = conn.execute(
            """
            SELECT
                i.id,
                c.nombre || ' ' || c.apellido AS cliente,
                p.nombre AS plan,
                u.username AS creado_por,
                i.fecha_registro AS fecha_registro,
                p.estado AS plan_estado,
                i.cliente_id AS cliente_id,
                i.plan_id AS plan_id
            FROM inscripciones i
            JOIN clientes c ON c.id = i.cliente_id
            JOIN planes p ON p.id = i.plan_id
            JOIN usuarios u ON u.id = i.usuario_id
            ORDER BY i.fecha_registro DESC
            """
        ).fetchall()
    else:
        clientes = conn.execute(
            """
            SELECT id, nombre, apellido
            FROM clientes
            ORDER BY id DESC
            """
        ).fetchall()
        planes = conn.execute(
            """
            SELECT id, nombre, precio, duracion, estado
            FROM planes
            WHERE estado = 'ACTIVO'
            ORDER BY precio DESC
            """
        ).fetchall()
        inscripciones = conn.execute(
            """
            SELECT
                i.id,
                c.nombre || ' ' || c.apellido AS cliente,
                p.nombre AS plan,
                i.fecha_registro AS fecha_registro,
                p.estado AS plan_estado,
                i.cliente_id AS cliente_id,
                i.plan_id AS plan_id
            FROM inscripciones i
            JOIN clientes c ON c.id = i.cliente_id
            JOIN planes p ON p.id = i.plan_id
            ORDER BY i.fecha_registro DESC
            """
        ).fetchall()

    planes_activas = conn.execute(
        "SELECT * FROM planes WHERE estado='ACTIVO' ORDER BY precio DESC"
    ).fetchall()

    conn.close()
    return render_template(
        "index.html",
        clientes=clientes,
        planes_activos=planes_activas,
        planes=planes,
        inscripciones=inscripciones,
    )


@app.route("/add", methods=["POST"])
@login_required
@permission_required("clientes.crear")
def add_cliente():
    nombre = (request.form.get("nombre") or "").strip()
    apellido = (request.form.get("apellido") or "").strip()
    direccion = (request.form.get("direccion") or "").strip()
    telefono1 = (request.form.get("telefono1") or "").strip()
    telefono2 = (request.form.get("telefono2") or "").strip()
    correo1 = (request.form.get("correo1") or "").strip()
    correo2 = (request.form.get("correo2") or "").strip()

    if not all([nombre, apellido, direccion, telefono1, correo1]):
        flash("Completa todos los campos obligatorios del cliente.", "error")
        return redirect(url_for("index"))

    err = validate_cliente_contactos(telefono1, telefono2, correo1, correo2)
    if err:
        flash(err, "error")
        return redirect(url_for("index"))

    conn = get_db()
    conn.execute(
        """
        INSERT INTO clientes(nombre, apellido, direccion, telefono1, telefono2, correo1, correo2)
        VALUES (?,?,?,?,?,?,?)
        """,
        (nombre, apellido, direccion, telefono1, telefono2.strip(), correo1, correo2.strip()),
    )
    conn.commit()
    conn.close()

    return redirect(url_for("index"))


@app.route("/edit/<int:cliente_id>", methods=["GET"])
@login_required
@permission_required("clientes.editar")
def edit_cliente(cliente_id: int):
    conn = get_db()
    cliente = conn.execute("SELECT * FROM clientes WHERE id=?", (cliente_id,)).fetchone()
    conn.close()
    if not cliente:
        flash("Cliente no encontrado.", "error")
        return redirect(url_for("index"))
    return render_template("edit.html", cliente=cliente)


@app.route("/update/<int:cliente_id>", methods=["POST"])
@login_required
@permission_required("clientes.editar")
def update_cliente(cliente_id: int):
    nombre = (request.form.get("nombre") or "").strip()
    apellido = (request.form.get("apellido") or "").strip()
    direccion = (request.form.get("direccion") or "").strip()
    telefono1 = (request.form.get("telefono1") or "").strip()
    telefono2 = (request.form.get("telefono2") or "").strip()
    correo1 = (request.form.get("correo1") or "").strip()
    correo2 = (request.form.get("correo2") or "").strip()

    if not all([nombre, apellido, direccion, telefono1, correo1]):
        flash("Completa todos los campos obligatorios del cliente.", "error")
        return redirect(url_for("edit_cliente", cliente_id=cliente_id))

    err = validate_cliente_contactos(telefono1, telefono2, correo1, correo2)
    if err:
        flash(err, "error")
        return redirect(url_for("edit_cliente", cliente_id=cliente_id))

    conn = get_db()
    conn.execute(
        """
        UPDATE clientes
        SET nombre=?, apellido=?, direccion=?, telefono1=?, telefono2=?, correo1=?, correo2=?
        WHERE id=?
        """,
        (nombre, apellido, direccion, telefono1, telefono2.strip(), correo1, correo2.strip(), cliente_id),
    )
    conn.commit()
    conn.close()
    return redirect(url_for("index"))


@app.route("/delete/<int:cliente_id>", methods=["GET"])
@login_required
@permission_required("clientes.eliminar")
def delete_cliente(cliente_id: int):
    conn = get_db()
    try:
        conn.execute("DELETE FROM clientes WHERE id=?", (cliente_id,))
        conn.commit()
    except sqlite3.IntegrityError:
        flash(
            "No se puede eliminar el cliente porque tiene inscripciones asociadas.",
            "error",
        )
    finally:
        conn.close()
    return redirect(url_for("index"))


@app.route("/inscribir", methods=["POST"])
@login_required
@permission_required("inscripciones.crear")
def inscribir():
    cliente_id = request.form.get("cliente_id")
    plan_id = request.form.get("plan_id")
    if not cliente_id or not plan_id:
        flash("Selecciona cliente y plan.", "error")
        return redirect(url_for("index"))

    cliente_id = int(cliente_id)
    plan_id = int(plan_id)

    conn = get_db()
    plan = conn.execute("SELECT id, estado FROM planes WHERE id=?", (plan_id,)).fetchone()
    if not plan:
        conn.close()
        flash("Plan no existe.", "error")
        return redirect(url_for("index"))
    if plan["estado"] != "ACTIVO":
        conn.close()
        flash("Solo puedes inscribirte en planes activos.", "error")
        return redirect(url_for("index"))

    conn.execute(
        """
        INSERT INTO inscripciones(cliente_id, plan_id, usuario_id)
        VALUES (?,?,?)
        """,
        (cliente_id, plan_id, session["user_id"]),
    )
    conn.commit()
    conn.close()

    return redirect(url_for("index"))


@app.route("/admin/register-user", methods=["GET", "POST"])
@login_required
@permission_required("usuarios.administrar")
def register_user():
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = request.form.get("password") or ""
        rol = (request.form.get("rol") or "").strip()

        if not username or not password or not rol:
            flash("Completa usuario, contrasena y rol.", "error")
            return render_template("register_user.html")

        pwd_err = validate_password_plain(password)
        if pwd_err:
            flash(pwd_err, "error")
            return render_template("register_user.html")

        if rol not in ("admin", "vendedor"):
            flash("Rol invalido. Usa admin o vendedor.", "error")
            return render_template("register_user.html")

        password_hash = sha256_hash(password)

        conn = get_db()
        try:
            conn.execute(
                """
                INSERT INTO usuarios(username, password_hash, rol)
                VALUES (?,?,?)
                """,
                (username, password_hash, rol),
            )
            conn.commit()
            flash(f"Usuario registrado: {username}", "ok")
        except sqlite3.IntegrityError:
            flash("Ese usuario ya existe (username repetido).", "error")
        finally:
            conn.close()

        return render_template("register_user.html")

    return render_template("register_user.html")


@app.route("/admin", methods=["GET"])
@login_required
@permission_required("administracion.panel")
def admin_panel():
    conn = get_db()
    usuarios = conn.execute(
        "SELECT id, username, rol, failed_attempts, locked_until FROM usuarios ORDER BY id"
    ).fetchall()
    planes_admin = conn.execute(
        "SELECT id, nombre, precio, duracion, estado FROM planes ORDER BY id"
    ).fetchall()
    auditoria = conn.execute(
        """
        SELECT
            a.id,
            a.evento,
            u.username AS usuario,
            a.inscripcion_id,
            a.fecha_auditoria
        FROM auditoria a
        JOIN usuarios u ON u.id = a.usuario_id
        ORDER BY a.fecha_auditoria DESC
        """
    ).fetchall()
    rbac_matriz = conn.execute(
        """
        SELECT rp.rol, p.codigo, p.descripcion
        FROM rol_permiso rp
        JOIN permiso p ON p.id = rp.permiso_id
        ORDER BY rp.rol, p.codigo
        """
    ).fetchall()
    conn.close()
    return render_template(
        "admin.html",
        usuarios=usuarios,
        planes_admin=planes_admin,
        auditoria=auditoria,
        rbac_matriz=rbac_matriz,
    )


@app.route("/admin/backup.sql")
@login_required
@permission_required("sistema.respaldar_bd")
def admin_download_backup():
    """RNF5: descarga del volcado SQL (mismo contenido que export_backup.py)."""
    if not os.path.isfile(DB_PATH):
        flash("No existe la base de datos para respaldar.", "error")
        return redirect(url_for("admin_panel"))
    try:
        body = dump_sql_text(DB_PATH)
    except OSError:
        flash("No se pudo generar la copia de seguridad.", "error")
        return redirect(url_for("admin_panel"))
    ts = datetime.datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    fname = f"gimnasio_respaldo_{ts}.sql"
    return Response(
        body.encode("utf-8"),
        mimetype="application/octet-stream",
        headers={"Content-Disposition": f'attachment; filename="{fname}"'},
    )


@app.route("/admin/validacion")
@login_required
@permission_required("sistema.validacion_sql")
def admin_validacion():
    """Objetivo del Word: validar tablas mediante consultas y visualización (solo lectura)."""
    conn = get_db()
    bloques = []
    for titulo, sql in VALIDATION_QUERIES:
        try:
            rows = conn.execute(sql).fetchall()
            keys = list(rows[0].keys()) if rows else []
        except sqlite3.Error as exc:
            rows = []
            keys = []
            bloques.append({"titulo": titulo, "sql": sql, "rows": rows, "keys": keys, "error": str(exc)})
            continue
        bloques.append({"titulo": titulo, "sql": sql.strip(), "rows": rows, "keys": keys, "error": None})
    conn.close()
    return render_template("validacion.html", bloques=bloques)


@app.route("/admin/plan/add", methods=["POST"])
@login_required
@permission_required("planes.administrar")
def admin_add_plan():
    """RF2 / RF4: alta de planes (solo administrador — RNF2)."""
    nombre = (request.form.get("nombre") or "").strip()
    duracion = (request.form.get("duracion") or "").strip()
    estado = (request.form.get("estado") or "ACTIVO").strip().upper()
    precio_raw = (request.form.get("precio") or "").strip()

    if not nombre or not duracion or not precio_raw:
        flash("Completa nombre, precio y duración del plan.", "error")
        return redirect(url_for("admin_panel"))

    if estado not in ("ACTIVO", "INACTIVO"):
        flash("Estado de plan inválido.", "error")
        return redirect(url_for("admin_panel"))

    try:
        precio = float(precio_raw)
    except ValueError:
        flash("El precio debe ser numérico.", "error")
        return redirect(url_for("admin_panel"))

    conn = get_db()
    conn.execute(
        """
        INSERT INTO planes(nombre, precio, duracion, estado)
        VALUES (?,?,?,?)
        """,
        (nombre, precio, duracion, estado),
    )
    conn.commit()
    conn.close()
    flash("Plan registrado.", "ok")
    return redirect(url_for("admin_panel"))


@app.route("/admin/plan/<int:plan_id>/estado", methods=["POST"])
@login_required
@permission_required("planes.administrar")
def admin_plan_estado(plan_id: int):
    """RF4: cambiar plan activo/inactivo (solo administrador)."""
    estado = (request.form.get("estado") or "").strip().upper()
    if estado not in ("ACTIVO", "INACTIVO"):
        flash("Estado inválido.", "error")
        return redirect(url_for("admin_panel"))

    conn = get_db()
    row = conn.execute("SELECT id FROM planes WHERE id=?", (plan_id,)).fetchone()
    if not row:
        conn.close()
        flash("Plan no encontrado.", "error")
        return redirect(url_for("admin_panel"))

    conn.execute("UPDATE planes SET estado=? WHERE id=?", (estado, plan_id))
    conn.commit()
    conn.close()
    flash("Estado del plan actualizado.", "ok")
    return redirect(url_for("admin_panel"))


# Consultas de validación (objetivo académico: "consultas y visualización de resultados").
VALIDATION_QUERIES: list[tuple[str, str]] = [
    (
        "1. Conteos mínimos requeridos (≥20 clientes, ≥20 inscripciones, ≥5 planes)",
        """
        SELECT
          (SELECT COUNT(*) FROM clientes) AS clientes,
          (SELECT COUNT(*) FROM inscripciones) AS inscripciones,
          (SELECT COUNT(*) FROM planes) AS planes
        """,
    ),
    (
        "2. RF4 — Distribución de planes por estado (activo / inactivo)",
        """
        SELECT estado, COUNT(*) AS cantidad
        FROM planes
        GROUP BY estado
        ORDER BY estado
        """,
    ),
    (
        "3. RF2 — Catálogo de planes (nombre, precio, duración)",
        """
        SELECT id, nombre, printf('%.2f', precio) AS precio_fmt, duracion, estado
        FROM planes
        ORDER BY id
        """,
    ),
    (
        "4. RF3 + integridad referencial — Inscripciones con cliente y plan válidos",
        """
        SELECT i.id, c.nombre || ' ' || c.apellido AS cliente, p.nombre AS plan, i.fecha_registro
        FROM inscripciones i
        JOIN clientes c ON c.id = i.cliente_id
        JOIN planes p ON p.id = i.plan_id
        ORDER BY i.id DESC
        LIMIT 15
        """,
    ),
    (
        "5. RNF4 — Últimos eventos de auditoría de inscripciones",
        """
        SELECT a.id, a.evento, u.username, a.inscripcion_id, a.fecha_auditoria
        FROM auditoria a
        JOIN usuarios u ON u.id = a.usuario_id
        ORDER BY a.fecha_auditoria DESC
        LIMIT 10
        """,
    ),
    (
        "6. RNF6 — Comprobación de claves foráneas (SQLite)",
        "PRAGMA foreign_key_check",
    ),
]


def _automation_login_enabled() -> bool:
    if "--no-automation" in sys.argv:
        return False
    v = os.environ.get("RUN_AUTOMATION_LOGIN", "1").strip().lower()
    return v not in ("0", "false", "no", "off")


def _start_automation_login_process() -> None:
    """Ejecuta automation_login.py en un hilo tras el arranque del servidor."""

    def runner() -> None:
        time.sleep(AUTOMATION_START_DELAY)
        try:
            subprocess.run(
                [sys.executable, AUTOMATION_SCRIPT],
                cwd=APP_DIR,
                check=False,
            )
        except OSError as exc:
            print(f"[automation_login] Error al ejecutar: {exc}", file=sys.stderr)

    threading.Thread(target=runner, daemon=True).start()


if __name__ == "__main__":
    init_db()
    if "--init-db" in sys.argv:
        print("database.db inicializada")
    else:
        # Con debug + reloader, solo el proceso hijo sirve la app; evitar dos Chrome.
        werk_child = os.environ.get("WERKZEUG_RUN_MAIN") == "true"
        if _automation_login_enabled() and (werk_child or not app.debug):
            _start_automation_login_process()
            print(
                f"[automation_login] Se ejecutará en ~{AUTOMATION_START_DELAY}s "
                f"(desactiva con --no-automation o RUN_AUTOMATION_LOGIN=0).",
                flush=True,
            )
        app.run(debug=True)

