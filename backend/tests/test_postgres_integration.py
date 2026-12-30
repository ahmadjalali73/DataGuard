import os
from datetime import date
from uuid import uuid4

import psycopg
import pytest
from fastapi.testclient import TestClient

from dataguard.api import create_app
from dataguard.postgres import PostgresConnector

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        os.environ.get("DATAGUARD_RUN_INTEGRATION") != "1",
        reason="start and seed both PostgreSQL databases before running integration tests",
    ),
]

CHECK_RUNS = "/api/v1/checks/minimum-daily-orders/runs"


def test_read_only_source_can_discover_and_count_its_data() -> None:
    dsn = os.environ["DATAGUARD_SOURCE_DSN"]
    connector = PostgresConnector(dsn, "sample")
    connector.test_connection()
    datasets = connector.discover_datasets()
    assert [(dataset.schema, dataset.table) for dataset in datasets] == [("sample", "orders")]
    assert [(column.name, column.data_type, column.nullable) for column in datasets[0].columns] == [
        ("id", "bigint", False),
        ("business_date", "date", False),
    ]
    assert connector.count_rows("orders", "business_date", date(2026, 1, 1)) == 120
    assert connector.count_rows("orders", "business_date", date(2026, 1, 2)) == 82
    assert connector.count_rows("orders", "business_date", date(2026, 1, 3)) == 0
    with psycopg.connect(dsn) as connection:
        assert connection.execute(
            """
            SELECT current_setting('transaction_read_only'),
                has_table_privilege('sample.orders', 'INSERT, UPDATE, DELETE, TRUNCATE'),
                has_schema_privilege('sample', 'CREATE'), has_database_privilege(current_database(), 'TEMP')
            """
        ).fetchone() == ("on", False, False, False)


def test_api_pass_fail_and_saved_result_after_app_restart() -> None:
    with TestClient(create_app()) as client:
        assert client.get("/health/live").status_code == 200
        assert client.get("/health/ready").status_code == 200
        assert client.post("/api/v1/sources/demo/test").status_code == 200
        assert client.get("/api/v1/sources/demo/datasets").json()[0]["table"] == "orders"
        passed = client.post(CHECK_RUNS, json={"partition_date": "2026-01-01"})
        failed = client.post(CHECK_RUNS, json={"partition_date": "2026-01-02"})
        assert passed.status_code == failed.status_code == 201
        passed_id = passed.json()["run_id"]
        failed_id = failed.json()["run_id"]
        assert client.post(CHECK_RUNS, json={"partition_date": "invalid"}).status_code == 422
        assert client.get(f"/api/v1/runs/{uuid4()}").status_code == 404

    with TestClient(create_app()) as restarted_client:
        passed = restarted_client.get(f"/api/v1/runs/{passed_id}").json()
        failed = restarted_client.get(f"/api/v1/runs/{failed_id}").json()
        assert (passed["outcome"], passed["observed_count"]) == ("passed", 120)
        assert (failed["outcome"], failed["observed_count"]) == ("failed", 82)
        assert failed["status"] == "completed"
        assert failed["minimum"] == 100
        assert failed["partition_date"] == "2026-01-02"
        assert failed["started_at"].endswith("Z")


def test_unreachable_postgres_becomes_saved_execution_error() -> None:
    unreachable = PostgresConnector("host=/no/dataguard/test/socket dbname=demo", "sample")
    with TestClient(create_app(connector=unreachable)) as client:
        assert client.get("/health/ready").status_code == 200
        assert client.get("/api/v1/sources/demo/datasets").json() == {"detail": "source_unavailable"}
        response = client.post(CHECK_RUNS, json={"partition_date": "2026-01-01"})
        assert response.status_code == 201
        result = client.get(f"/api/v1/runs/{response.json()['run_id']}").json()
        assert result["status"] == result["outcome"] == "error"
        assert result["observed_count"] is None
        assert result["error_code"] == "source_unavailable"
