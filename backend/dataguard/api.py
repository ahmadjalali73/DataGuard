import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import UTC, date, datetime
from typing import Literal
from uuid import UUID

from fastapi import FastAPI, HTTPException, Request
from pydantic import AwareDatetime, BaseModel, ConfigDict, field_validator
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError

from dataguard.domain import (
    DEMO_CHECK,
    Connector,
    Dataset,
    ErrorCode,
    Outcome,
    SourceError,
)
from dataguard.persistence import RunStore
from dataguard.postgres import PostgresConnector
from dataguard.service import execute_check

SOURCE_ID = "demo"
SOURCE_SCHEMA = "sample"


class RunRequest(BaseModel):
    partition_date: date


class RunCreated(BaseModel):
    run_id: UUID


class RunResult(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    check_id: str
    dataset: str
    partition_column: str
    partition_date: date
    minimum: int
    observed_count: int | None
    status: Literal["completed", "error"]
    outcome: Outcome
    error_code: ErrorCode | None
    started_at: AwareDatetime
    finished_at: AwareDatetime

    @field_validator("started_at", "finished_at")
    @classmethod
    def utc(cls, value: datetime) -> datetime:
        return value.astimezone(UTC)


def create_app(
    *, database_url: str | None = None, connector: Connector | None = None
) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        app.state.connector = connector if connector is not None else PostgresConnector(
            os.environ["DATAGUARD_SOURCE_DSN"], SOURCE_SCHEMA
        )
        engine = create_engine(
            database_url or os.environ["DATAGUARD_DATABASE_URL"],
            connect_args={"connect_timeout": 3},
            pool_pre_ping=True,
            hide_parameters=True,
        )
        app.state.runs = RunStore(engine)
        try:
            yield
        finally:
            engine.dispose()

    app = FastAPI(title="DataGuard", lifespan=lifespan)

    @app.get("/health/live")
    def live() -> dict[str, str]:
        return {"status": "live"}

    @app.get("/health/ready")
    def ready(request: Request) -> dict[str, str]:
        runs: RunStore = request.app.state.runs
        try:
            dependencies_ready = runs.ready()
        except SQLAlchemyError:
            dependencies_ready = False
        if not dependencies_ready:
            raise HTTPException(503, "internal_database_not_ready")
        return {"status": "ready"}

    @app.post("/api/v1/sources/{source_id}/test")
    def test_source(source_id: str, request: Request) -> dict[str, str]:
        source = get_source(source_id, request)
        try:
            source.test_connection()
        except SourceError as error:
            raise HTTPException(503, error.code) from None
        return {"status": "connected"}

    @app.get("/api/v1/sources/{source_id}/datasets")
    def discover(source_id: str, request: Request) -> list[Dataset]:
        source = get_source(source_id, request)
        try:
            return source.discover_datasets()
        except SourceError as error:
            raise HTTPException(503, error.code) from None

    @app.post("/api/v1/checks/{check_id}/runs", status_code=201)
    def trigger(check_id: str, body: RunRequest, request: Request) -> RunCreated:
        if check_id != DEMO_CHECK.id:
            raise HTTPException(404, "check_not_found")
        result = execute_check(get_source(SOURCE_ID, request), DEMO_CHECK, body.partition_date)
        runs: RunStore = request.app.state.runs
        try:
            run_id = runs.save(
                DEMO_CHECK, f"{SOURCE_SCHEMA}.{DEMO_CHECK.table}", body.partition_date, result
            )
        except SQLAlchemyError:
            raise HTTPException(503, "run_storage_unavailable") from None
        return RunCreated(run_id=run_id)

    @app.get("/api/v1/runs/{run_id}")
    def get_run(run_id: UUID, request: Request) -> RunResult:
        runs: RunStore = request.app.state.runs
        try:
            run = runs.get(run_id)
        except SQLAlchemyError:
            raise HTTPException(503, "run_storage_unavailable") from None
        if run is None:
            raise HTTPException(404, "run_not_found")
        return RunResult.model_validate(run)

    return app


def get_source(source_id: str, request: Request) -> Connector:
    if source_id != SOURCE_ID:
        raise HTTPException(404, "source_not_found")
    connector: Connector = request.app.state.connector
    return connector


app = create_app()
