"""Validated read-only tools over the manufacturing database."""

from __future__ import annotations

import json
from typing import Any

import duckdb
import sqlglot
from sqlglot import exp

from ..config import settings


class QueryRejected(ValueError):
    """Raised when a query violates the read-only query policy."""


def _validate_sql(sql: str) -> None:
    statements = sqlglot.parse(sql, read="duckdb")
    if len(statements) != 1:
        raise QueryRejected("Exactly one SQL statement is allowed")
    statement = statements[0]
    if not isinstance(statement, exp.Select):
        raise QueryRejected("Only SELECT or WITH statements are allowed")


def query_manufacturing_data(sql: str, max_rows: int | None = None) -> dict[str, Any]:
    _validate_sql(sql)
    limit = min(max_rows or settings.max_rows, settings.max_rows)
    connection = duckdb.connect(str(settings.duckdb_path), read_only=True)
    try:
        cursor = connection.execute(sql)
        rows = cursor.fetchmany(limit + 1)
        if len(rows) > limit:
            raise QueryRejected(f"Query returned more than {limit} rows")
        columns = [item[0] for item in cursor.description]
    finally:
        connection.close()
    return {
        "columns": columns,
        "rows": [dict(zip(columns, row, strict=True)) for row in rows],
        "row_count": len(rows),
    }


def manifest_summary() -> dict[str, Any]:
    manifest = json.loads(settings.manifest_path.read_text())
    return {
        "dataset": manifest["name"],
        "files": manifest["files"],
        "doi": manifest["doi"],
        "licence": manifest["licence"],
        "checksum": manifest["checksum"],
        "record_url": manifest["record_url"],
    }


def coverage_result() -> dict[str, Any]:
    sql = """
    WITH response_keys AS (
        SELECT DISTINCT lot, wafer
        FROM response
    ),
    equipment_keys AS (
        SELECT DISTINCT lot, wafer
        FROM equipment1
    )
    SELECT COUNT(*)::BIGINT AS missing_equipment_1_wafers
    FROM response_keys r
    LEFT JOIN equipment_keys e USING (lot, wafer)
    WHERE e.lot IS NULL
    """
    result = query_manufacturing_data(sql, max_rows=1)
    result["sql"] = " ".join(sql.split())
    result["source_files"] = ["response.csv", "equipment1.csv"]
    return result


def sensor_comparison_result() -> dict[str, Any]:
    sensors = ", ".join(f"sensor_{number}" for number in range(1, 25))
    sql = f"""
    WITH observations AS (
        UNPIVOT equipment1
        ON {sensors}
        INTO NAME sensor_name VALUE sensor_value
    ),
    response_classes AS (
        SELECT DISTINCT lot, wafer, "class"
        FROM response
    ),
    means AS (
        SELECT o.sensor_name, r."class", AVG(o.sensor_value) AS mean_value
        FROM observations o
        JOIN response_classes r USING (lot, wafer)
        GROUP BY o.sensor_name, r."class"
    ),
    pivoted AS (
        SELECT sensor_name,
               MAX(CASE WHEN "class" = 'good' THEN mean_value END) AS good_mean,
               MAX(CASE WHEN "class" = 'bad' THEN mean_value END) AS bad_mean
        FROM means
        GROUP BY sensor_name
    )
    SELECT sensor_name,
           ROUND(good_mean, 6) AS good_mean,
           ROUND(bad_mean, 6) AS bad_mean,
           ROUND(
               ABS(bad_mean - good_mean) /
               GREATEST(ABS(good_mean), ABS(bad_mean), 1e-12),
               6
           ) AS separation_score
    FROM pivoted
    ORDER BY separation_score DESC, sensor_name
    LIMIT 24
    """
    result = query_manufacturing_data(sql, max_rows=24)
    result["sql"] = " ".join(sql.split())
    result["source_files"] = ["response.csv", "equipment1.csv"]
    return result


def schema_missing_fields(fields: list[str]) -> dict[str, Any]:
    sql = """
    SELECT table_name, column_name, data_type
    FROM information_schema.columns
    WHERE table_schema = 'main'
    ORDER BY table_name, ordinal_position
    """
    result = query_manufacturing_data(sql, max_rows=100)
    column_names = {row["column_name"].lower() for row in result["rows"]}
    missing = [field for field in fields if field.lower() not in column_names]
    result["sql"] = " ".join(sql.split())
    result["source_files"] = ["response.csv", "equipment1.csv", "equipment2.csv"]
    result["missing_fields"] = missing
    return result
