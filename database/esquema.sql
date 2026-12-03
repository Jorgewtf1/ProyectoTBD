/* =====================================================================
   Sistema de Inventario por Sucursal - Esquema (SQL Server)
   Proyecto: catálogo de productos por sucursal con existencias.
   ===================================================================== */

IF DB_ID('InventarioDB') IS NULL
    CREATE DATABASE InventarioDB;
GO

USE InventarioDB;
GO

-- Limpieza (orden inverso a las dependencias)
DROP TABLE IF EXISTS producto;
DROP TABLE IF EXISTS categoria;
DROP TABLE IF EXISTS trabajador;
DROP TABLE IF EXISTS sucursal;
GO

/* 1. SUCURSAL - las tiendas */
CREATE TABLE sucursal (
    idsucursal  INT IDENTITY(1,1) PRIMARY KEY,
    nombre      VARCHAR(80)  NOT NULL UNIQUE,
    direccion   VARCHAR(150) NULL
);
GO

/* 2. TRABAJADOR - para el login */
CREATE TABLE trabajador (
    idtrabajador    INT IDENTITY(1,1) PRIMARY KEY,
    nombre          VARCHAR(60)  NOT NULL,
    usuario         VARCHAR(40)  NOT NULL UNIQUE,
    contrasena_hash VARCHAR(255) NOT NULL,
    idsucursal      INT          NOT NULL,
    activo          BIT          NOT NULL DEFAULT 1,
    CONSTRAINT fk_trabajador_sucursal
        FOREIGN KEY (idsucursal) REFERENCES sucursal(idsucursal)
);
GO

/* 3. CATEGORIA - para agrupar productos (Bebidas, Panadería, etc.) */
CREATE TABLE categoria (
    idcategoria INT IDENTITY(1,1) PRIMARY KEY,
    nombre      VARCHAR(50) NOT NULL UNIQUE
);
GO

/* 4. PRODUCTO - el corazón del proyecto */
CREATE TABLE producto (
    idproducto  INT IDENTITY(1,1) PRIMARY KEY,
    nombre      VARCHAR(100)  NOT NULL,
    precio      DECIMAL(10,2) NOT NULL DEFAULT 0
        CONSTRAINT ck_producto_precio CHECK (precio >= 0),
    existencia  INT           NOT NULL DEFAULT 0
        CONSTRAINT ck_producto_existencia CHECK (existencia >= 0),
    idsucursal  INT           NOT NULL,
    idcategoria INT           NULL,
    activo      BIT           NOT NULL DEFAULT 1,
    fecha_alta  DATETIME2     NOT NULL DEFAULT GETDATE(),
    CONSTRAINT fk_producto_sucursal
        FOREIGN KEY (idsucursal)  REFERENCES sucursal(idsucursal),
    CONSTRAINT fk_producto_categoria
        FOREIGN KEY (idcategoria) REFERENCES categoria(idcategoria)
);
GO

/* 5. DATOS DE PRUEBA */
INSERT INTO sucursal (nombre, direccion) VALUES
    ('Sucursal Centro', 'Av. Principal 100'),
    ('Sucursal Norte',  'Calle 5 de Mayo 250'),
    ('Sucursal Sur',    'Blvd. Constitución 780');
GO

INSERT INTO categoria (nombre) VALUES
    ('Bebidas'),
    ('Panadería'),
    ('Abarrotes'),
    ('Limpieza'),
    ('Snacks');
GO

PRINT 'Base InventarioDB creada correctamente.';
GO