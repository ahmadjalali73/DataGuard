from datetime import date, datetime
from typing import Literal
from uuid import UUID, uuid4

from sqlalchemy import BigInteger, CheckConstraint, DateTime, Engine, String, text
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from dataguard.domain import MinimumRowCount
from dataguard.service import CheckExecution

SCHEMA_REVISION = "0001_check_runs"


class Base(DeclarativeBase):
    pass


class Run(Base):
    __tablename__ = "check_runs"
    __table_args__ = (
        CheckConstraint(
            "(outcome IN ('passed', 'failed') AND observed_count IS NOT NULL "
            "AND observed_count >= 0 AND error_code IS NULL) OR "
            "(outcome = 'error' AND observed_count IS NULL AND error_code IS NOT NULL)",
            name="check_runs_valid_outcome",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True)
    check_id: Mapped[str] = mapped_column(String(80))
    dataset: Mapped[str] = mapped_column(String(128))
    partition_column: Mapped[str] = mapped_column(String(64))
    partition_date: Mapped[date]
    minimum: Mapped[int] = mapped_column(BigInteger)
    observed_count: Mapped[int | None] = mapped_column(BigInteger)
    outcome: Mapped[str] = mapped_column(String(12))
    error_code: Mapped[str | None] = mapped_column(String(40))
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    finished_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    @property
    def status(self) -> Literal["completed", "error"]:
        return "error" if self.outcome == "error" else "completed"


class RunStore:
    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def ready(self) -> bool:
        with self._engine.connect() as connection:
            versions = connection.execute(text("SELECT version_num FROM alembic_version"))
            return versions.scalars().all() == [SCHEMA_REVISION]

    def save(
        self, check: MinimumRowCount, dataset: str, partition_date: date, result: CheckExecution
    ) -> UUID:
        run_id = uuid4()
        with Session(self._engine) as session, session.begin():
            session.add(
                Run(
                    id=run_id,
                    check_id=check.id,
                    dataset=dataset,
                    partition_column=check.partition_column,
                    partition_date=partition_date,
                    minimum=check.minimum,
                    observed_count=result.observed_count,
                    outcome=result.outcome,
                    error_code=result.error_code,
                    started_at=result.started_at,
                    finished_at=result.finished_at,
                )
            )
        return run_id

    def get(self, run_id: UUID) -> Run | None:
        with Session(self._engine) as session:
            return session.get(Run, run_id)
