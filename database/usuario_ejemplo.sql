/* =====================================================================
   Crear un usuario de login para el sistema.

   PASO 1 (en la terminal, carpeta backend, con el venv activado):
     python seguridad.py MiClave123
   Eso imprime un hash tipo: pbkdf2_sha256$200000$....$....
   Cópialo y pégalo abajo en lugar de PEGA_AQUI_EL_HASH.

   PASO 2: ejecuta este script en SSMS sobre InventarioDB.
   ===================================================================== */

USE InventarioDB;
GO

INSERT INTO trabajador (nombre, usuario, contrasena_hash, idsucursal, activo)
VALUES ('Jorge', 'jorge', 'PEGA_AQUI_EL_HASH', 1, 1);
GO

PRINT 'Usuario creado. Entra con ese usuario y la contraseña que usaste en seguridad.py';
GO