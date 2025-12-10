# api/alertasAutomaticas.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.config.database import get_db
from backend.core.coreServices import obtenerAlertas


router = APIRouter(tags=["Alertas"])

@router.get("/alertas/")
def alertas(nivel: str = "alto", limite: int = 20, db: Session = Depends(get_db)):
    rows = obtenerAlertas(db, nivel=nivel, limite=limite)
    return [{"id": r.id, "comentario": r.comentario, "stress_level": r.stress_level,
                "categories": r.categories, "summary": r.summary, "fecha": r.fecha} for r in rows]
