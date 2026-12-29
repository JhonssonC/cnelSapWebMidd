import os
import secrets
from fastapi import APIRouter, Depends, Header, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.database import get_db
from ..schemas import AdminRegisterUser, ImputUser, RegisteredKeyOut
from ..utils import exists_key, exists_user, generate_user, regenerate_key, validate_user

router = APIRouter()


def verify_admin_key(x_admin_key: str = Header(default=None, alias="X-Admin-Key")):
    admin_secret = os.getenv("ADMIN_API_KEY", "").strip()
    if not admin_secret:
        raise HTTPException(
            status_code=503,
            detail="Registro por API deshabilitado: ADMIN_API_KEY no está configurada en el servidor",
        )
    if not x_admin_key or not secrets.compare_digest(x_admin_key, admin_secret):
        raise HTTPException(status_code=403, detail="No autorizado: X-Admin-Key inválida o ausente")


# Endpoint protegido para registrar un nuevo usuario / llave (nueva o importada)
@router.post("/registrar/")
def registrar_usuario(
    data: AdminRegisterUser,
    db: Session = Depends(get_db),
    _: None = Depends(verify_admin_key),
):
    usuario_clean = (data.usuario or "").strip()
    if len(usuario_clean) < 3 or len(data.clave or "") < 6:
        raise HTTPException(
            status_code=400,
            detail="El usuario debe tener al menos 3 caracteres y la clave al menos 6 caracteres",
        )
    if exists_user(usuario_clean, db):
        raise HTTPException(status_code=400, detail="Usuario ya existe")

    custom_key = data.llave.strip() if data.llave and data.llave.strip() else None
    if custom_key and exists_key(custom_key, db):
        raise HTTPException(status_code=400, detail="La llave especificada ya está registrada")

    usr = generate_user(
        data,
        db,
        custom_key=custom_key,
        habilitado=data.habilitado,
        superuser=data.superuser,
    )
    if not usr:
        raise HTTPException(status_code=400, detail="No se pudo generar el usuario")

    out = RegisteredKeyOut.model_validate(usr)
    return JSONResponse(
        status_code=201,
        content={"message": "Usuario y llave registrados correctamente", "data": out.model_dump()},
    )


# Endpoint para regenerar la llave (solo usuarios existentes y habilitados)
@router.post("/regenerar/")
def regenerar_llave(data: ImputUser, db: Session = Depends(get_db)):
    usr_valid = validate_user(data.usuario, data.clave, db)
    if not usr_valid:
        raise HTTPException(status_code=404, detail="Usuario o clave incorrecta, o usuario deshabilitado")
    reg_key = regenerate_key(data, db)
    if not reg_key:
        raise HTTPException(status_code=400, detail="No se pudo generar llave")
    return JSONResponse(status_code=200, content={"new key": reg_key})
