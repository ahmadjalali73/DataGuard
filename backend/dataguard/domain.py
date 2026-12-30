from dataclasses import dataclass
from datetime import date
from typing import Literal, Protocol

ErrorCode = Literal["source_timeout", "source_unavailable", "source_query_failed"]
Outcome = Literal["passed", "failed", "error"]


@dataclass(frozen=True)
class Column:
    name: str
    data_type: str
    nullable: bool


@dataclass(frozen=True)
class Dataset:
    schema: str
    table: str
    columns: tuple[Column, ...]


class SourceError(Exception):
    def __init__(self, code: ErrorCode) -> None:
        super().__init__(code)
        self.code = code


class Connector(Protocol):
    def test_connection(self) -> None: ...

    def discover_datasets(self) -> list[Dataset]: ...

    def count_rows(
        self, table: str, partition_column: str, partition_date: date
    ) -> int: ...


@dataclass(frozen=True)
class MinimumRowCount:
    id: str
    table: str
    partition_column: str
    minimum: int

    def evaluate(self, observed_count: int) -> Literal["passed", "failed"]:
        return "passed" if observed_count >= self.minimum else "failed"


DEMO_CHECK = MinimumRowCount("minimum-daily-orders", "orders", "business_date", 100)
