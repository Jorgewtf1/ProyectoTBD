"""
main.py - API del Sistema de Inventario (FastAPI).

Arrancar:   uvicorn main:app --reload
Documentación interactiva:  http://localhost:8000/docs
"""
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, RedirectResponse
from pydantic import BaseModel, Field

import db
from seguridad import verificar_contrasena

app = FastAPI(title="Sistema de Inventario - API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def _error(e: Exception, codigo: int = 400):
    raise HTTPException(status_code=codigo, detail=str(e))


# =====================================================================
# Modelos de entrada (lo que la página manda al backend)
# =====================================================================
class LoginEntrada(BaseModel):
    usuario: str
    contrasena: str


class ProductoEntrada(BaseModel):
    nombre: str = Field(min_length=1, max_length=100)
    precio: float = Field(ge=0)
    existencia: int = Field(ge=0)
    idsucursal: int
    idcategoria: int | None = None


class ProductoEditar(BaseModel):
    nombre: str = Field(min_length=1, max_length=100)
    precio: float = Field(ge=0)
    existencia: int = Field(ge=0)
    idcategoria: int | None = None


# =====================================================================
# General
# =====================================================================
@app.get("/api/salud", tags=["General"])
def salud():
    """Verifica que la API y la base de datos respondan."""
    try:
        db.consultar("SELECT 1 AS ok")
        return {"api": "ok", "base_de_datos": "conectada"}
    except Exception as e:
        return {"api": "ok", "base_de_datos": f"error: {e}"}


@app.post("/api/login", tags=["General"])
def login(datos: LoginEntrada):
    filas = db.consultar("""
        SELECT t.idtrabajador, t.nombre, t.idsucursal, RTRIM(s.nombre) AS sucursal, t.contrasena_hash
        FROM trabajador t
        JOIN sucursal s ON s.idsucursal = t.idsucursal
        WHERE t.usuario = ? AND t.activo = 1
    """, (datos.usuario.strip(),))
    if not filas:
        return {"ok": False, "codigo": "USUARIO_NO_ENCONTRADO"}
    t = filas[0]
    if not verificar_contrasena(datos.contrasena, t["contrasena_hash"]):
        return {"ok": False, "codigo": "CONTRASENA_INCORRECTA"}
    t.pop("contrasena_hash")
    return {"ok": True, "usuario": t}


@app.get("/api/sucursales", tags=["General"])
def sucursales():
    """Lista de sucursales para el selector."""
    return db.consultar("SELECT idsucursal, RTRIM(nombre) AS nombre, direccion FROM sucursal ORDER BY nombre")


@app.get("/api/categorias", tags=["General"])
def categorias():
    """Lista de categorías para el formulario de producto."""
    return db.consultar("SELECT idcategoria, nombre FROM categoria ORDER BY nombre")


# =====================================================================
# Productos (el CRUD completo)
# =====================================================================
@app.get("/api/productos/{idsucursal}", tags=["Productos"])
def listar_productos(idsucursal: int):
    """Inventario de una sucursal: todos sus productos activos."""
    return db.consultar("""
        SELECT p.idproducto, p.nombre, p.precio, p.existencia,
               p.idcategoria, c.nombre AS categoria
        FROM producto p
        LEFT JOIN categoria c ON c.idcategoria = p.idcategoria
        WHERE p.idsucursal = ? AND p.activo = 1
        ORDER BY p.nombre
    """, (idsucursal,))


@app.post("/api/productos", tags=["Productos"])
def agregar_producto(p: ProductoEntrada):
    """Agrega un producto nuevo a una sucursal."""
    idproducto = db.ejecutar("""
        INSERT INTO producto (nombre, precio, existencia, idsucursal, idcategoria)
        OUTPUT INSERTED.idproducto
        VALUES (?, ?, ?, ?, ?)
    """, (p.nombre.strip(), p.precio, p.existencia, p.idsucursal, p.idcategoria))
    return {"idproducto": idproducto, "ok": True}


@app.put("/api/productos/{idproducto}", tags=["Productos"])
def editar_producto(idproducto: int, p: ProductoEditar):
    """Modifica nombre, precio, existencia o categoría de un producto."""
    db.ejecutar("""
        UPDATE producto
        SET nombre = ?, precio = ?, existencia = ?, idcategoria = ?
        WHERE idproducto = ?
    """, (p.nombre.strip(), p.precio, p.existencia, p.idcategoria, idproducto))
    return {"idproducto": idproducto, "ok": True}


@app.delete("/api/productos/{idproducto}", tags=["Productos"])
def eliminar_producto(idproducto: int):
    """Elimina un producto (borrado lógico: lo marca como inactivo)."""
    db.ejecutar("UPDATE producto SET activo = 0 WHERE idproducto = ?", (idproducto,))
    return {"idproducto": idproducto, "ok": True}


# =====================================================================
# Frontend: se sirve en http://localhost:8000/app/
# =====================================================================
_RAIZ = Path(__file__).resolve().parent.parent
FRONTEND = _RAIZ / "frontend" if (_RAIZ / "frontend" / "login.html").is_file() else _RAIZ
PAGINAS = {"login.html", "inventario.html", "tema.css", "tema.js"}

if (FRONTEND / "login.html").is_file():
    @app.get("/", include_in_schema=False)
    @app.get("/app", include_in_schema=False)
    @app.get("/app/", include_in_schema=False)
    def raiz():
        return RedirectResponse("/app/login.html")

    @app.get("/app/{archivo}", include_in_schema=False)
    def pagina(archivo: str):
        if archivo not in PAGINAS or not (FRONTEND / archivo).is_file():
            raise HTTPException(status_code=404, detail="No encontrado")
        return FileResponse(FRONTEND / archivo, headers={"Cache-Control": "no-cache"})