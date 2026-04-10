-- Respaldo completo generado por export_backup.py (RNF5)
BEGIN TRANSACTION;
CREATE TABLE auditoria(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            evento TEXT NOT NULL,
            usuario_id INTEGER NOT NULL,
            inscripcion_id INTEGER NOT NULL,
            fecha_auditoria TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
            FOREIGN KEY(usuario_id) REFERENCES usuarios(id) ON DELETE RESTRICT,
            FOREIGN KEY(inscripcion_id) REFERENCES inscripciones(id) ON DELETE RESTRICT
        );
INSERT INTO "auditoria" VALUES(1,'INSCRIPCION_CREADA',1,1,'2026-03-20 15:37:18');
INSERT INTO "auditoria" VALUES(2,'INSCRIPCION_CREADA',2,2,'2026-03-20 15:37:18');
INSERT INTO "auditoria" VALUES(3,'INSCRIPCION_CREADA',1,3,'2026-03-20 15:37:18');
INSERT INTO "auditoria" VALUES(4,'INSCRIPCION_CREADA',2,4,'2026-03-20 15:37:18');
INSERT INTO "auditoria" VALUES(5,'INSCRIPCION_CREADA',1,5,'2026-03-20 15:37:18');
INSERT INTO "auditoria" VALUES(6,'INSCRIPCION_CREADA',2,6,'2026-03-20 15:37:18');
INSERT INTO "auditoria" VALUES(7,'INSCRIPCION_CREADA',1,7,'2026-03-20 15:37:18');
INSERT INTO "auditoria" VALUES(8,'INSCRIPCION_CREADA',2,8,'2026-03-20 15:37:18');
INSERT INTO "auditoria" VALUES(9,'INSCRIPCION_CREADA',1,9,'2026-03-20 15:37:18');
INSERT INTO "auditoria" VALUES(10,'INSCRIPCION_CREADA',2,10,'2026-03-20 15:37:18');
INSERT INTO "auditoria" VALUES(11,'INSCRIPCION_CREADA',1,11,'2026-03-20 15:37:18');
INSERT INTO "auditoria" VALUES(12,'INSCRIPCION_CREADA',2,12,'2026-03-20 15:37:18');
INSERT INTO "auditoria" VALUES(13,'INSCRIPCION_CREADA',1,13,'2026-03-20 15:37:18');
INSERT INTO "auditoria" VALUES(14,'INSCRIPCION_CREADA',2,14,'2026-03-20 15:37:18');
INSERT INTO "auditoria" VALUES(15,'INSCRIPCION_CREADA',1,15,'2026-03-20 15:37:18');
INSERT INTO "auditoria" VALUES(16,'INSCRIPCION_CREADA',2,16,'2026-03-20 15:37:18');
INSERT INTO "auditoria" VALUES(17,'INSCRIPCION_CREADA',1,17,'2026-03-20 15:37:18');
INSERT INTO "auditoria" VALUES(18,'INSCRIPCION_CREADA',2,18,'2026-03-20 15:37:18');
INSERT INTO "auditoria" VALUES(19,'INSCRIPCION_CREADA',1,19,'2026-03-20 15:37:18');
INSERT INTO "auditoria" VALUES(20,'INSCRIPCION_CREADA',2,20,'2026-03-20 15:37:18');
INSERT INTO "auditoria" VALUES(21,'INSCRIPCION_CREADA',1,21,'2026-04-08 17:29:57');
CREATE TABLE clientes(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            apellido TEXT NOT NULL,
            direccion TEXT NOT NULL,
            telefono1 TEXT NOT NULL,
            telefono2 TEXT,
            correo1 TEXT NOT NULL,
            correo2 TEXT
        );
INSERT INTO "clientes" VALUES(1,'Juan','Gómez','Calle 1 #10-20','3000001','3100001','juan.gómez1@correo.com','juan1@correo2.com');
INSERT INTO "clientes" VALUES(2,'Laura','Pérez','Carrera 5 #20-10','3000002','3100002','laura.pérez2@correo.com','laura2@correo2.com');
INSERT INTO "clientes" VALUES(3,'Carlos','Rodríguez','Avenida Central 123','3000003','3100003','carlos.rodríguez3@correo.com','carlos3@correo2.com');
INSERT INTO "clientes" VALUES(4,'María','Sánchez','Sector Norte Casa 7','3000004','3100004','maría.sánchez4@correo.com','maría4@correo2.com');
INSERT INTO "clientes" VALUES(5,'Andrés','Ramírez','Manzana 3 Lote 9','3000005','3100005','andrés.ramírez5@correo.com','andrés5@correo2.com');
INSERT INTO "clientes" VALUES(6,'Sofía','Torres','Barrio San José','3000006','3100006','sofía.torres6@correo.com','sofía6@correo2.com');
INSERT INTO "clientes" VALUES(7,'Pedro','Flores','Calle 1 #10-20','3000007','3100007','pedro.flores7@correo.com','pedro7@correo2.com');
INSERT INTO "clientes" VALUES(8,'Valentina','Díaz','Carrera 5 #20-10','3000008','3100008','valentina.díaz8@correo.com','valentina8@correo2.com');
INSERT INTO "clientes" VALUES(9,'Juan','Gómez','Avenida Central 123','3000009','3100009','juan.gómez9@correo.com','juan9@correo2.com');
INSERT INTO "clientes" VALUES(10,'Laura','Pérez','Sector Norte Casa 7','3000010','3100010','laura.pérez10@correo.com','laura10@correo2.com');
INSERT INTO "clientes" VALUES(11,'Carlos','Rodríguez','Manzana 3 Lote 9','3000011','3100011','carlos.rodríguez11@correo.com','carlos11@correo2.com');
INSERT INTO "clientes" VALUES(12,'María','Sánchez','Barrio San José','3000012','3100012','maría.sánchez12@correo.com','maría12@correo2.com');
INSERT INTO "clientes" VALUES(13,'Andrés','Ramírez','Calle 1 #10-20','3000013','3100013','andrés.ramírez13@correo.com','andrés13@correo2.com');
INSERT INTO "clientes" VALUES(14,'Sofía','Torres','Carrera 5 #20-10','3000014','3100014','sofía.torres14@correo.com','sofía14@correo2.com');
INSERT INTO "clientes" VALUES(15,'Pedro','Flores','Avenida Central 123','3000015','3100015','pedro.flores15@correo.com','pedro15@correo2.com');
INSERT INTO "clientes" VALUES(16,'Valentina','Díaz','Sector Norte Casa 7','3000016','3100016','valentina.díaz16@correo.com','valentina16@correo2.com');
INSERT INTO "clientes" VALUES(17,'Juan','Gómez','Manzana 3 Lote 9','3000017','3100017','juan.gómez17@correo.com','juan17@correo2.com');
INSERT INTO "clientes" VALUES(18,'Laura','Pérez','Barrio San José','3000018','3100018','laura.pérez18@correo.com','laura18@correo2.com');
INSERT INTO "clientes" VALUES(19,'Carlos','Rodríguez','Calle 1 #10-20','3000019','3100019','carlos.rodríguez19@correo.com','carlos19@correo2.com');
INSERT INTO "clientes" VALUES(20,'María','Sánchez','Carrera 5 #20-10','3000020','3100020','maría.sánchez20@correo.com','maría20@correo2.com');
INSERT INTO "clientes" VALUES(21,'ClienteAutoadmin1774039985','Generado','Direccion Auto 1774039985','30074039985','31022119955','auto.admin.1774039985@correo.com','auto2.admin.1774039985@correo.com');
INSERT INTO "clientes" VALUES(22,'ClienteAutoadmin1774040188','Generado','Direccion Auto 1774040188','30074040188','31022120564','auto.admin.1774040188@correo.com','auto2.admin.1774040188@correo.com');
INSERT INTO "clientes" VALUES(23,'ClienteAutoadmin1774040215','Generado','Direccion Auto 1774040215','30074040215','31022120645','auto.admin.1774040215@correo.com','auto2.admin.1774040215@correo.com');
INSERT INTO "clientes" VALUES(24,'ClienteAutoadmin1774040244','Generado','Direccion Auto 1774040244','30074040244','31022120732','auto.admin.1774040244@correo.com','auto2.admin.1774040244@correo.com');
INSERT INTO "clientes" VALUES(25,'ClienteAutoadmin1774040544','Generado','Direccion Auto 1774040544','30074040544','31022121632','auto.admin.1774040544@correo.com','auto2.admin.1774040544@correo.com');
INSERT INTO "clientes" VALUES(26,'ClienteAutoadmin1774040567','Generado','Direccion Auto 1774040567','30074040567','31022121701','auto.admin.1774040567@correo.com','auto2.admin.1774040567@correo.com');
INSERT INTO "clientes" VALUES(27,'ClienteAutoadmin1774040976','Generado','Direccion Auto 1774040976','30074040976','31022122928','auto.admin.1774040976@correo.com','auto2.admin.1774040976@correo.com');
INSERT INTO "clientes" VALUES(28,'ClienteAutoadmin1774041126','Generado','Direccion Auto 1774041126','30074041126','31022123378','auto.admin.1774041126@correo.com','auto2.admin.1774041126@correo.com');
INSERT INTO "clientes" VALUES(29,'ClienteAutoadmin1774041322','Generado','Direccion Auto 1774041322','30074041322','31022123966','auto.admin.1774041322@correo.com','auto2.admin.1774041322@correo.com');
INSERT INTO "clientes" VALUES(30,'ClienteAutoadmin1774041460','Generado','Direccion Auto 1774041460','30074041460','31022124380','auto.admin.1774041460@correo.com','auto2.admin.1774041460@correo.com');
INSERT INTO "clientes" VALUES(31,'ClienteAutoadmin1774041636','Generado','Direccion Auto 1774041636','30074041636','31022124908','auto.admin.1774041636@correo.com','auto2.admin.1774041636@correo.com');
INSERT INTO "clientes" VALUES(32,'ClienteAutoadmin1774041760','Generado','Direccion Auto 1774041760','30074041760','31022125280','auto.admin.1774041760@correo.com','auto2.admin.1774041760@correo.com');
INSERT INTO "clientes" VALUES(33,'ClienteAutoadmin1774041928','Generado','Direccion Auto 1774041928','30074041928','31022125784','auto.admin.1774041928@correo.com','auto2.admin.1774041928@correo.com');
INSERT INTO "clientes" VALUES(34,'ClienteAutoadmin1774041960','Generado','Direccion Auto 1774041960','30074041960','31022125880','auto.admin.1774041960@correo.com','auto2.admin.1774041960@correo.com');
INSERT INTO "clientes" VALUES(35,'ClienteAutoadmin1774043250','Generado','Direccion Auto 1774043250','30074043250','31022129750','auto.admin.1774043250@correo.com','auto2.admin.1774043250@correo.com');
INSERT INTO "clientes" VALUES(37,'awe','clavijo','nose','3219553125','234444445','juan@','pedro@');
CREATE TABLE inscripciones(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id INTEGER NOT NULL,
            plan_id INTEGER NOT NULL,
            usuario_id INTEGER NOT NULL,
            fecha_registro TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
            FOREIGN KEY(cliente_id) REFERENCES clientes(id) ON DELETE RESTRICT,
            FOREIGN KEY(plan_id) REFERENCES planes(id) ON DELETE RESTRICT,
            FOREIGN KEY(usuario_id) REFERENCES usuarios(id) ON DELETE RESTRICT
        );
INSERT INTO "inscripciones" VALUES(1,1,1,1,'2026-03-20 15:37:18');
INSERT INTO "inscripciones" VALUES(2,2,2,2,'2026-03-20 15:37:18');
INSERT INTO "inscripciones" VALUES(3,3,3,1,'2026-03-20 15:37:18');
INSERT INTO "inscripciones" VALUES(4,4,4,2,'2026-03-20 15:37:18');
INSERT INTO "inscripciones" VALUES(5,5,5,1,'2026-03-20 15:37:18');
INSERT INTO "inscripciones" VALUES(6,6,1,2,'2026-03-20 15:37:18');
INSERT INTO "inscripciones" VALUES(7,7,2,1,'2026-03-20 15:37:18');
INSERT INTO "inscripciones" VALUES(8,8,3,2,'2026-03-20 15:37:18');
INSERT INTO "inscripciones" VALUES(9,9,4,1,'2026-03-20 15:37:18');
INSERT INTO "inscripciones" VALUES(10,10,5,2,'2026-03-20 15:37:18');
INSERT INTO "inscripciones" VALUES(11,11,1,1,'2026-03-20 15:37:18');
INSERT INTO "inscripciones" VALUES(12,12,2,2,'2026-03-20 15:37:18');
INSERT INTO "inscripciones" VALUES(13,13,3,1,'2026-03-20 15:37:18');
INSERT INTO "inscripciones" VALUES(14,14,4,2,'2026-03-20 15:37:18');
INSERT INTO "inscripciones" VALUES(15,15,5,1,'2026-03-20 15:37:18');
INSERT INTO "inscripciones" VALUES(16,16,1,2,'2026-03-20 15:37:18');
INSERT INTO "inscripciones" VALUES(17,17,2,1,'2026-03-20 15:37:18');
INSERT INTO "inscripciones" VALUES(18,18,3,2,'2026-03-20 15:37:18');
INSERT INTO "inscripciones" VALUES(19,19,4,1,'2026-03-20 15:37:18');
INSERT INTO "inscripciones" VALUES(20,20,5,2,'2026-03-20 15:37:18');
INSERT INTO "inscripciones" VALUES(21,37,1,1,'2026-04-08 17:29:57');
CREATE TABLE permiso(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT NOT NULL UNIQUE,
            descripcion TEXT NOT NULL
        );
INSERT INTO "permiso" VALUES(1,'clientes.ver_completo','Ver ficha completa de clientes (dirección, correos, teléfonos)');
INSERT INTO "permiso" VALUES(2,'clientes.crear','Crear clientes');
INSERT INTO "permiso" VALUES(3,'clientes.editar','Editar clientes');
INSERT INTO "permiso" VALUES(4,'clientes.eliminar','Eliminar clientes');
INSERT INTO "permiso" VALUES(5,'planes.ver_todos','Ver catálogo completo de planes (activos e inactivos)');
INSERT INTO "permiso" VALUES(6,'planes.administrar','Crear planes y cambiar estado activo/inactivo');
INSERT INTO "permiso" VALUES(7,'inscripciones.crear','Registrar inscripciones cliente-plan');
INSERT INTO "permiso" VALUES(8,'usuarios.administrar','Dar de alta usuarios y asignar rol');
INSERT INTO "permiso" VALUES(9,'administracion.panel','Acceder al panel de administración');
INSERT INTO "permiso" VALUES(10,'auditoria.consultar','Consultar eventos de auditoría');
INSERT INTO "permiso" VALUES(11,'sistema.validacion_sql','Ejecutar validación por consultas SQL');
CREATE TABLE planes(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            precio REAL NOT NULL,
            duracion TEXT NOT NULL,
            estado TEXT NOT NULL DEFAULT 'ACTIVO',
            CHECK (estado IN ('ACTIVO','INACTIVO'))
        );
INSERT INTO "planes" VALUES(1,'Plan Básico',49.99,'4 semanas','INACTIVO');
INSERT INTO "planes" VALUES(2,'Plan Intermedio',79.99,'8 semanas','ACTIVO');
INSERT INTO "planes" VALUES(3,'Plan Avanzado',119.99,'12 semanas','ACTIVO');
INSERT INTO "planes" VALUES(4,'Plan Express',29.99,'2 semanas','ACTIVO');
INSERT INTO "planes" VALUES(5,'Plan Inactivo',999.0,'16 semanas','ACTIVO');
CREATE TABLE rol_permiso(
            rol TEXT NOT NULL,
            permiso_id INTEGER NOT NULL,
            PRIMARY KEY (rol, permiso_id),
            FOREIGN KEY (permiso_id) REFERENCES permiso(id) ON DELETE CASCADE
        );
INSERT INTO "rol_permiso" VALUES('admin',1);
INSERT INTO "rol_permiso" VALUES('admin',2);
INSERT INTO "rol_permiso" VALUES('admin',3);
INSERT INTO "rol_permiso" VALUES('admin',4);
INSERT INTO "rol_permiso" VALUES('admin',5);
INSERT INTO "rol_permiso" VALUES('admin',6);
INSERT INTO "rol_permiso" VALUES('admin',7);
INSERT INTO "rol_permiso" VALUES('admin',8);
INSERT INTO "rol_permiso" VALUES('admin',9);
INSERT INTO "rol_permiso" VALUES('admin',10);
INSERT INTO "rol_permiso" VALUES('admin',11);
INSERT INTO "rol_permiso" VALUES('vendedor',7);
CREATE TABLE usuarios(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            rol TEXT NOT NULL,
            failed_attempts INTEGER NOT NULL DEFAULT 0,
            locked_until TEXT
        );
INSERT INTO "usuarios" VALUES(1,'admin','b5af2beb9b7fd5aa4eb21b61925bd3856793e54e0a39052fbcfaf5b477fd07f3','admin',0,NULL);
INSERT INTO "usuarios" VALUES(2,'vendedor','ab8c94f9c9e5431a62726074b102061dbfc97788dab5d4d450fc81aada29d541','vendedor',0,NULL);
INSERT INTO "usuarios" VALUES(5,'vendedor2','086b2f9722bb89b1de53dd245aa9396757fc9be44e6096e524fab88042488b34','vendedor',0,NULL);
CREATE TRIGGER tr_inscripcion_auditoria
        AFTER INSERT ON inscripciones
        BEGIN
            INSERT INTO auditoria(evento, usuario_id, inscripcion_id, fecha_auditoria)
            VALUES ('INSCRIPCION_CREADA', NEW.usuario_id, NEW.id, CURRENT_TIMESTAMP);
        END;
CREATE TRIGGER tr_inscripcion_fecha_inmutable
        BEFORE UPDATE ON inscripciones
        FOR EACH ROW
        WHEN NEW.fecha_registro != OLD.fecha_registro
        BEGIN
            SELECT RAISE(ABORT, 'fecha_registro no puede alterarse (auditoría)');
        END;
CREATE TRIGGER tr_auditoria_fecha_inmutable
        BEFORE UPDATE ON auditoria
        FOR EACH ROW
        WHEN NEW.fecha_auditoria != OLD.fecha_auditoria
        BEGIN
            SELECT RAISE(ABORT, 'fecha_auditoria no puede alterarse');
        END;
CREATE INDEX idx_inscripciones_cliente ON inscripciones(cliente_id);
CREATE INDEX idx_inscripciones_plan ON inscripciones(plan_id);
CREATE INDEX idx_inscripciones_fecha ON inscripciones(fecha_registro);
DELETE FROM "sqlite_sequence";
INSERT INTO "sqlite_sequence" VALUES('usuarios',29);
INSERT INTO "sqlite_sequence" VALUES('planes',5);
INSERT INTO "sqlite_sequence" VALUES('clientes',37);
INSERT INTO "sqlite_sequence" VALUES('auditoria',21);
INSERT INTO "sqlite_sequence" VALUES('inscripciones',21);
INSERT INTO "sqlite_sequence" VALUES('permiso',99);
COMMIT;
