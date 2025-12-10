# ia/iaCore.py
from __future__ import annotations
from typing import Dict, Any, List, Iterable, Optional, Tuple
from dataclasses import dataclass
from functools import lru_cache
import logging

from transformers import pipeline, Pipeline
from backend.ia.configIA import IAConfig
from backend.ia.preProcesamiento import limpiarTextoBasico

logger = logging.getLogger("NLPAnalyzer")
if not logger.handlers:
    import sys
    h = logging.StreamHandler(sys.stdout)
    logger.addHandler(h)
logger.setLevel(logging.INFO)

def _trim(text: str, n: int) -> str:
    text = (text or "").strip()
    return text if len(text) <= n else text[:n].rsplit(" ", 1)[0]

def _meaningful(text: str) -> bool:
    return isinstance(text, str) and len(text.strip()) >= 3

@dataclass
class ModelRegistry:
    cfg: IAConfig

    @lru_cache(maxsize=1)
    def sentiment(self) -> Pipeline:
        logger.info("Cargando modelo de Sentiment...")
        return pipeline("sentiment-analysis", model=self.cfg.sentiment_model, device=-1, truncation=True)

    @lru_cache(maxsize=1)
    def emotion(self) -> Pipeline:
        logger.info("Cargando modelo de Emotion...")
        return pipeline("text-classification", model=self.cfg.emotion_model, top_k=1, device=-1, truncation=True)

    @lru_cache(maxsize=1)
    def zeroshot(self) -> Pipeline:
        logger.info("Cargando modelo Zero-shot...")
        return pipeline("zero-shot-classification", model=self.cfg.zeroshot_model, device=-1, truncation=True)

    @lru_cache(maxsize=1)
    def summarizer(self) -> Pipeline:
        logger.info("Cargando modelo Summarization...")
        return pipeline("summarization", model=self.cfg.summarizer_model, device=-1, truncation=True)

class NLPAnalyzer:
    def __init__(self, cfg: Optional[IAConfig] = None):
        self.cfg = cfg or IAConfig()
        self.m = ModelRegistry(self.cfg)

    def _emotion(self, text: str) -> Tuple[str, float]:
        if not _meaningful(text): return ("desconocida", 0.0)
        try:
            out = self.m.emotion()(_trim(text, self.cfg.max_len_models))
            pred = out[0]
            return str(pred["label"]).lower(), float(pred["score"])
        except Exception as e:
            logger.warning(f"Emotion fail: {e}")
            return ("desconocida", 0.0)

    def _stress(self, text: str) -> Tuple[str, Dict[str,float]]:
        if not _meaningful(text): return ("bajo", {"positive":0.0,"neutral":1.0,"negative":0.0})
        try:
            out = self.m.sentiment()(_trim(text, self.cfg.max_len_models))
            raw = str(out[0]["label"]).lower()
            sent = "negative" if "neg" in raw else "positive" if "pos" in raw else "neutral"
            level = self.cfg.stress_map.get(sent, "medio")
            dist = {"positive":0.0,"neutral":0.0,"negative":0.0}
            dist[sent] = float(out[0]["score"])
            # refuerzo por palabras
            low = text.lower()
            if level != "alto" and any(k in low for k in self.cfg.stress_keywords["alto"]): level = "alto"
            elif level == "bajo" and any(k in low for k in self.cfg.stress_keywords["medio"]): level = "medio"
            return level, dist
        except Exception as e:
            logger.warning(f"Stress fail: {e}")
            return ("medio", {"positive":0.0,"neutral":1.0,"negative":0.0})

    def _categories(self, text: str, top_k: int = 3) -> List[Tuple[str, float]]:
        if not _meaningful(text): return []
        try:
            out = self.m.zeroshot()(_trim(text, self.cfg.max_len_models), self.cfg.categorias, multi_label=True)
            pairs = [(lab, float(scr)) for lab, scr in zip(out["labels"], out["scores"]) if scr >= self.cfg.min_score_categoria]
            pairs.sort(key=lambda x: x[1], reverse=True)
            return pairs[:top_k]
        except Exception as e:
            logger.warning(f"Zero-shot fail: {e}")
            return []

    def _summary(self, text: str) -> str:
        if not _meaningful(text): return ""
        if len(text) <= 140: return text
        try:
            out = self.m.summarizer()(_trim(text, self.cfg.max_len_summary), max_length=80, min_length=25, do_sample=False)
            return out[0]["summary_text"].strip()
        except Exception as e:
            logger.warning(f"Summarize fail: {e}")
            return _trim(text, 160)

    # ----------- API pública -----------
    def analyze_comment(self, text: str, meta: dict | None = None) -> Dict[str, Any]:
        meta = meta or {}
        txt = limpiarTextoBasico(text or "")
        if not _meaningful(txt):
            return {
                "emotion": {"label":"desconocida","score":0.0},
                "stress": {"level":"bajo","sentiment_dist":{"positive":0.0,"neutral":1.0,"negative":0.0}},
                "categories": [], "summary":"", "suggestion":"Comentario no informativo; solicita más detalle.",
                "meta": meta
            }
        emo_label, emo_score = self._emotion(txt)
        stress_level, dist = self._stress(txt)
        cats = self._categories(txt)
        summary = self._summary(txt)
        top_labels = [c for c,_ in cats]

        suggestion = "Continuar seguimiento."
        if stress_level == "alto":
            if "sobrecarga laboral" in top_labels or "recursos insuficientes" in top_labels:
                suggestion = "Revisar carga de trabajo y reasignar recursos."
            elif "comunicación" in top_labels:
                suggestion = "Mejorar canales y tiempos de respuesta."
            else:
                suggestion = "Agendar 1:1 para identificar factores de estrés."
        elif stress_level == "medio":
            suggestion = "Monitorear tendencia y abrir espacios de feedback."
        else:
            if "satisfacción general" in top_labels or "motivación" in top_labels:
                suggestion = "Reforzar reconocimientos y buenas prácticas."

        meta_out = dict(meta)
        if "comentario" in meta_out and "comentario_original" not in meta_out:
            meta_out["comentario_original"] = meta_out.get("comentario", "")

        return {
            "emotion": {"label": emo_label, "score": emo_score},
            "stress": {"level": stress_level, "sentiment_dist": dist},
            "categories": [{"label": c, "score": s} for c, s in cats],
            "summary": summary,
            "suggestion": suggestion,
            "meta": meta_out
        }

    def batch_analyze(self, rows: Iterable[dict], text_key: str = "comentario", meta_keys: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        meta_keys = meta_keys or ["departamento","equipo","fecha","comentario"]
        out: List[Dict[str, Any]] = []
        for i, row in enumerate(rows):
            try:
                txt = str(row.get(text_key, "") or "")
                meta = {k: row.get(k) for k in meta_keys if k in row}
                out.append(self.analyze_comment(txt, meta))
            except Exception as e:
                logger.error(f"Fila {i} falló: {e}")
                out.append({
                    "emotion":{"label":"error","score":0.0},
                    "stress":{"level":"desconocido","sentiment_dist":{}},
                    "categories":[], "summary":"", "suggestion":"No se pudo analizar.",
                    "meta":{"row_index": i, "error": str(e)}
                })
        return out
