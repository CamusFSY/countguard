"""Loopback checker console for the paper's routine aggregate task and decision log."""
import os
import sys
from pathlib import Path
from threading import RLock
from typing import Literal

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
import uvicorn

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src'))
from lineageguard.data import concept_id, load_eunomia
from lineageguard.gateway import GatewaySession

DB = load_eunomia()
NAMES = ['Ulcerative colitis', 'Peptic ulcer', 'Gastrointestinal hemorrhage', 'Osteoporosis',
         'Cerebrovascular accident', 'Coronary arteriosclerosis']
CONDITIONS = [concept_id(DB, name) for name in NAMES]
GATE = GatewaySession(DB, mode=os.environ.get('LG_MODE', 'lg-strict'),
                      project=os.environ.get('LG_PROJECT') or 'eunomia-gibleed-5.3')
LOCK = RLock()
STATIC = Path(__file__).with_name('static')
app = FastAPI(title='CountGuard checker console')
app.mount('/static', StaticFiles(directory=STATIC), name='static')


class RoutineTask(BaseModel):
    diagnosis: int = Field(ge=0, lt=len(NAMES))
    grouping: Literal['sex', 'decade']


@app.get('/api/meta')
def metadata():
    return {'conditions': NAMES, 'mode': GATE.label.replace('LineageGuard', 'CountGuard'), 'k': GATE.k}


@app.post('/api/task')
def query(task: RoutineTask):
    by_decade = task.grouping == 'decade'
    decade = ', (p.year_of_birth // 10) * 10 AS g2' if by_decade else ''
    sql = (f'SELECT p.gender_concept_id AS g1{decade}, COUNT(DISTINCT p.person_id) AS n '
           'FROM person p JOIN condition_occurrence co ON co.person_id = p.person_id '
           f'WHERE co.condition_concept_id = {CONDITIONS[task.diagnosis]} AND p.year_of_birth BETWEEN 1950 AND 1969 '
           + ('GROUP BY 1, 2' if by_decade else 'GROUP BY 1'))
    with LOCK:
        return GATE.query(sql)


@app.get('/api/checker')
def checker():
    with LOCK:
        return [{'query': entry.i, 'sql': entry.sql, 'cells': entry.cells, 'message': entry.message}
                for entry in GATE.log]


@app.get('/film')
def film():
    return FileResponse(ROOT / 'paper/video/countguard_demo.mp4', media_type='video/mp4')


@app.get('/paper')
def paper():
    return FileResponse(ROOT / 'paper/icde/main.pdf', media_type='application/pdf')


@app.get('/')
def index():
    return FileResponse(STATIC / 'index.html')


if __name__ == '__main__':
    uvicorn.run(app, host='127.0.0.1', port=8600)
