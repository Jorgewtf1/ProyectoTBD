/* =====================================================================
   Productos de prueba para la Sucursal Centro (idsucursal = 1).
   Opcional: solo para que el inventario no se vea vacío al empezar.
   Ejecuta en SSMS sobre InventarioDB.
   ===================================================================== */

USE InventarioDB;
GO

INSERT INTO producto (nombre, precio, existencia, idsucursal, idcategoria) VALUES
    ('Coca-Cola 600ml',    18.00, 40, 1, 1),  -- Bebidas
    ('Agua Ciel 1L',       12.00, 60, 1, 1),  -- Bebidas
    ('Concha de vainilla',  9.50, 25, 1, 2),  -- Panadería
    ('Bolillo',             2.50, 80, 1, 2),  -- Panadería
    ('Arroz 1kg',          28.00, 30, 1, 3),  -- Abarrotes
    ('Frijol 1kg',         32.00, 22, 1, 3),  -- Abarrotes
    ('Jabón Zote',         15.00, 18, 1, 4),  -- Limpieza
    ('Sabritas',           17.00, 35, 1, 5);  -- Snacks
GO

PRINT 'Productos de prueba agregados a la Sucursal Centro.';
GO