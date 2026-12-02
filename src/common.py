"""Shared helpers: paths, config, DuckDB connection, logging, cleaning."""
import logging
import re
from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CONFIG_DIR = PROJECT_ROOT / "config"
DATA_DIR = PROJECT_ROOT / "data"


def load_yaml(name):
    with open(CONFIG_DIR / name, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def load_settings():
    return load_yaml("settings.yaml")


def load_thresholds():
    return load_yaml("thresholds.yaml")


def load_mapping():
    """Return {raw_tag: (standard_metric, statement)}."""
    mapping = load_yaml("metric_mapping.yaml")
    out = {}
    for standard, info in mapping.items():
        for tag in info["tags"]:
            out[tag] = (standard, info["statement"])
    return out


def load_metric_statements():
    mapping = load_yaml("metric_mapping.yaml")
    return {std: info["statement"] for std, info in mapping.items()}


def setup_logging(level=logging.INFO):
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    return logging.getLogger("fip")


logger = setup_logging()


def connect_db(path=None):
    """Connect to the warehouse DuckDB file (created on first use)."""
    import duckdb

    db_path = Path(path) if path else DATA_DIR / "warehouse.duckdb"
    db_path.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(db_path))
    return con


def read_sql_file(con, path):
    """Execute a .sql file, return the last result as a DataFrame (or None).
    Line comments are stripped first: a ';' inside a comment must not
    split the SQL (that broke the outliers query once)."""
    raw = Path(path).read_text(encoding="utf-8")
    lines = [line.split("--")[0] for line in raw.splitlines()]
    sql = "\n".join(lines)
    result = None
    for stmt in [s.strip() for s in sql.split(";") if s.strip()]:
        result = con.execute(stmt)
    try:
        return result.fetchdf()
    except Exception:
        return None


SUFFIXES = {"inc", "ltd", "corp", "corporation", "llc", "plc", "sa", "ag", "nv", "co", "company", "group", "holdings"}


def clean_company_name(name):
    """Lowercase, strip punctuation, drop legal suffixes. 'Apple Inc.' and
    'APPLE INC' both become 'apple'. Returns '' for missing names."""
    if name is None:
        return ""
    text = str(name).lower().strip()
    text = re.sub(r"[^a-z0-9 ]", " ", text)
    words = [w for w in text.split() if w not in SUFFIXES]
    return " ".join(words)


def run_sql_files(con, folder, log=None):
    """Run every .sql file in a folder, in filename order."""
    folder = Path(folder)
    for path in sorted(folder.glob("*.sql")):
        if log:
            log.info("running %s", path.name)
        read_sql_file(con, path)
