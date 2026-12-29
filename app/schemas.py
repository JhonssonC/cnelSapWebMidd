import datetime
from typing import Optional
from datetime import datetime
from pydantic import BaseModel

    
class ImputUser(BaseModel):
    usuario: str
    clave: str

class AdminRegisterUser(ImputUser):
    llave: Optional[str] = None
    habilitado: bool = True
    superuser: bool = False

class RegisteredKeyOut(BaseModel):
    usuario: str
    llave: str
    habilitado: bool
    superuser: bool

    class Config:
        from_attributes = True
    
class AportalUser(ImputUser):
    llave: str
    
class ResumenDeGestion(AportalUser):
    id_reporte: int = 915
    id: int = 915
    par_uni: str = '07'
    par_pro: str = ''
    par_can: str = ''
    par_sec: str = ''
    par_dep: str = ''
    par_ges: str = ''
    par_contra: str = '17312'
    par_cua: str = ''
    fec_ini: str = '01/05/2025'
    fec_fin: str = '15/05/2025'
    
class UserValidationRequest(ImputUser):
    llave: str
    superuser: Optional[bool] = False
    habilitado: Optional[bool] = False
    
    class Config:
        from_attributes = True

# Esquema de Pydantic para la tabla de ApiRequestModel
class ApiRequestModelBase(BaseModel):
    usuario_api: str
    clave_api: str
    endpoint: str
    
class ApiRequestModelInput(ApiRequestModelBase):
    llave: str
    data: dict = None
    
class AportalLogout(BaseModel):
    llave: str
    sessionDict: dict = None

class ApiRequestModel(ApiRequestModelBase):
    usuario_id: int
    data: str
    status: int
    
    class Config:
        from_attributes = True
    
# Esquema de Pydantic para la tabla de secuencias
class SequenceBase(BaseModel):
    x: float
    y: float
    sequence: str
    descripcion: str
    mru: str

class SequenceCreate(SequenceBase):
    pass

class Sequence(SequenceBase):
    id: str

    class Config:
        from_attributes = True

# Esquema de Pydantic para la tabla de tramitaciones
class TramitacionBase(BaseModel):

    fechahora: datetime
    cuadrilla: str
    ccontrato: str 
    orden: str
    tipo: str
    tramiteSar: str
    tramiteBpm: str
    nombe_cliente: str
    novedad: str
    observacion: str
    resultado: str
    se_desconecto: str
    se_corto: str
    fabrica: str
    marca: str
    lectura: str

class TramitacionCreate(TramitacionBase):
    llave: str
    pass

class Tramitacion(TramitacionBase):
    id: int

    class Config:
        from_attributes = True
        
        
        
class Coordinate(BaseModel):
    x: float
    y: float
    
    
## Codigos

class Grupo_sch(BaseModel):
    clase: str
    codigo_grupo: str
    desc_cod_grup: str

    class Config:
        from_attributes = True
        
class Cierre_sch(BaseModel):
    codigo_cierre: str
    desc_cod_cierr: str
    codigo_grupo: str  # Relación con Grupo
    
    class Config:
        from_attributes = True
        
##Contrato
class Contratosap(BaseModel):
    usuario :str
    searchhelp :Optional[str]= 'OUTLL'
    usuario_web_orden :Optional[str]= None #UsuarioWebOrden# Werk
    usuario_web_orden_desc :Optional[str]= None
    lote :Optional[str]= None #Lote# arbpl
    acreedor :Optional[str]= None #Acreedor# Lifnr
    acreedor_desc :Optional[str]= None
    contrato :Optional[str]= None #contrato# Ebeln
    contrato_desc :Optional[str]= None
    posicion_cont :Optional[str]= None #posicion Contable# Ebelp
    posicion_cont_desc :Optional[str]= None
    
    class Config:
        from_attributes = True

class AportalCookiesBase(BaseModel):
    llave: str
    app: str = 'ACIIS'
    cookies_json: Optional[str] = None
    last_saved: Optional[datetime] = None
    last_used: Optional[datetime] = None

class AportalCookiesCreate(AportalCookiesBase):
    pass

class AportalCookiesOut(AportalCookiesBase):
    class Config:
        from_attributes = True
