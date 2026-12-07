"""Data loaders: Eunomia GiBleed (OMOP CDM 5.3) and a scalable synthetic OMOP-like generator."""
import os
from pathlib import Path

import duckdb

DEFAULT_DATA = Path(__file__).resolve().parents[2] / 'data/raw/GiBleed_5.3'


def load_eunomia():
    directory = Path(os.environ.get('COUNTGUARD_DATA_DIR', DEFAULT_DATA))
    if not (directory / 'PERSON.csv').is_file():
        raise FileNotFoundError('Run python data/fetch_eunomia.py or set COUNTGUARD_DATA_DIR to the GiBleed_5.3 directory.')
    con = duckdb.connect()
    tables = {'person': 'person_id, gender_concept_id, year_of_birth, month_of_birth, day_of_birth, race_concept_id',
              'condition_occurrence': 'person_id, condition_concept_id', 'concept': 'concept_id, concept_name'}
    for table, columns in tables.items():
        con.execute(f'CREATE TABLE {table} AS SELECT {columns} FROM read_csv_auto(?)',
                    [str(directory / (table.upper() + '.csv'))])
    return con


def concept_id(con, name):
    r = con.execute("SELECT concept_id FROM concept WHERE concept_name = ?", [name]).fetchone()
    if r is None:
        raise KeyError(name)
    return int(r[0])


def top_conditions(con, n=30):
    return [int(r[0]) for r in con.execute("""SELECT condition_concept_id, count(DISTINCT person_id) c
              FROM condition_occurrence GROUP BY 1 ORDER BY 2 DESC, 1 LIMIT ?""", [n]).fetchall()]


def make_synthetic(n_persons: int, seed: int = 6):
    """OMOP-like person + condition_occurrence with Eunomia's public schema; 10 conditions."""
    con = duckdb.connect()
    con.execute(f"SELECT setseed({(seed % 100) / 100})")
    con.execute(f"""CREATE TABLE person AS SELECT i AS person_id,
        CASE WHEN random() < 0.5 THEN 8507 ELSE 8532 END AS gender_concept_id,
        (1920 + floor(random()*86))::INT AS year_of_birth,
        (1 + floor(random()*12))::INT AS month_of_birth,
        (1 + floor(random()*28))::INT AS day_of_birth,
        ([8527, 8516, 8515, 0])[1 + floor(random()*4)::INT] AS race_concept_id
        FROM range({n_persons}) t(i)""")
    prev = [0.30, 0.20, 0.15, 0.10, 0.08, 0.05, 0.04, 0.03, 0.02, 0.01]
    parts = [f"SELECT person_id, {100 + j} AS condition_concept_id FROM person WHERE random() < {p}"
             for j, p in enumerate(prev)]
    con.execute("CREATE TABLE condition_occurrence AS " + " UNION ALL ".join(parts))
    con.execute("CREATE TABLE concept AS SELECT 100 + i AS concept_id, 'cond_' || i AS concept_name FROM range(10) t(i)")
    return con
