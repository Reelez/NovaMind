# api/analizarLote.py
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.config.database import get_db
from backend.utils.helpers import cargarCSV
from backend.ia.iaCore import NLPAnalyzer
from backend.core.coreServices import guardarAnalisisLote


router = APIRouter(tags=["Analisis"])

analyzer = NLPAnalyzer()

class LotePayload(BaseModel):
    ruta_csv: str

@router.post("/analizar-lote/")
def analizarLote(payload: LotePayload, db: Session = Depends(get_db)):
    try:
        filas = cargarCSV(payload.ruta_csv)
        resultados = analyzer.batch_analyze(filas)
        guardados = guardarAnalisisLote(db, resultados)
        return {"status":"ok","procesados": len(resultados), "guardados": guardados}
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="CSV no encontrado")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analizando lote: {e}")
