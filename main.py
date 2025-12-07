from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
import json
from pathlib import Path

app = FastAPI(title="API Áreas Protegidas - Demo", version="1.0")

# CORS: permite cualquier origen (para desarrollo). En producción restringir dominios.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # para pruebas local y emulador
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Cargar datos desde JSON en el arranque
BASE_DIR = Path(__file__).parent
DATA_FILE = BASE_DIR / "data" / "areas.json"

def load_data():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

@app.get("/areas", response_model=List[dict])
def list_areas(tipo: Optional[str] = Query(None, description="Filtrar por tipo"),
               busqueda: Optional[str] = Query(None, description="Texto de búsqueda (nombre/area)")):
    """
    Devuelve el listado de áreas protegidas.
    Parámetros opcionales:
      - tipo: filtro exacto por tipo (ej: parque_nacional)
      - busqueda: búsqueda parcial en el campo 'area' (insensible a mayúsculas)
    """
    data = load_data()

    # filtro por tipo si está presente
    if tipo:
        data = [a for a in data if str(a.get("tipo", "")).lower() == tipo.lower()]

    # búsqueda parcial en 'area' o 'provincia'
    if busqueda:
        q = busqueda.lower()
        data = [
            a for a in data
            if q in str(a.get("area", "")).lower() or q in str(a.get("provincia", "")).lower()
        ]

    return data


@app.get("/areas/{area_id}", response_model=dict)
def get_area(area_id: str):
    """
    Devuelve el detalle de un área por id.
    """
    data = load_data()
    for a in data:
        if str(a.get("id")) == str(area_id):
            return a
    raise HTTPException(status_code=404, detail="Área no encontrada")
