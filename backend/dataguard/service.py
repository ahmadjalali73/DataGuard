from dataclasses import dataclass
from datetime import UTC, date, datetime

from dataguard.domain import Connector, ErrorCode, MinimumRowCount, Outcome, SourceError


@dataclass(frozen=True)
class CheckExecution:
    outcome: Outcome
    observed_count: int | None
    error_code: ErrorCode | None
    started_at: datetime
    finished_at: datetime


def execute_check(
    connector: Connector, check: MinimumRowCount, partition_date: date
) -> CheckExecution:
    started_at = datetime.now(UTC)
    try:
        observed = connector.count_rows(check.table, check.partition_column, partition_date)
    except SourceError as error:
        return CheckExecution("error", None, error.code, started_at, datetime.now(UTC))
    return CheckExecution(check.evaluate(observed), observed, None, started_at, datetime.now(UTC))
