# api/manejarHistoricos.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.config.database import get_db
from backend.core.coreServices import obtenerHistoricos


router = APIRouter(tags=["Historicos"])

@router.get("/historicos/")
def historicos(limit: int = 100, db: Session = Depends(get_db)):
    rows = obtenerHistoricos(db, limit=limit)
    # Serialización simple
    return [
        {
            "id": r.id,
            "comentario": r.comentario,
            "emotion_label": r.emotion_label,
            "stress_level": r.stress_level,
            "categories": r.categories,
            "summary": r.summary,
            "departamento": r.departamento,
            "equipo": r.equipo,
            "fecha": r.fecha,
            "created_at": str(r.created_at)
        } for r in rows
    ]
