from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date

import psycopg
from psycopg import sql
from psycopg.rows import TupleRow

from dataguard.domain import Column, Dataset, SourceError


class PostgresConnector:
    def __init__(self, dsn: str, schema: str) -> None:
        self._dsn = dsn
        self._schema = schema

    @contextmanager
    def _connect(self) -> Iterator[psycopg.Connection[TupleRow]]:
        try:
            with psycopg.connect(
                self._dsn, connect_timeout=3, options="-c statement_timeout=5000"
            ) as connection:
                connection.read_only = True
                yield connection
        except psycopg.errors.QueryCanceled:
            raise SourceError("source_timeout") from None
        except psycopg.OperationalError:
            raise SourceError("source_unavailable") from None
        except psycopg.Error:
            raise SourceError("source_query_failed") from None

    def test_connection(self) -> None:
        with self._connect() as connection:
            connection.execute("SELECT 1")

    def discover_datasets(self) -> list[Dataset]:
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT t.relname, c.attname, format_type(c.atttypid, c.atttypmod),
                       NOT c.attnotnull
                FROM pg_catalog.pg_class AS t
                JOIN pg_catalog.pg_namespace AS n ON n.oid = t.relnamespace
                JOIN pg_catalog.pg_attribute AS c ON c.attrelid = t.oid
                WHERE n.nspname = %s AND t.relkind IN ('r', 'p')
                  AND c.attnum > 0 AND NOT c.attisdropped
                  AND has_schema_privilege(n.oid, 'USAGE')
                  AND has_table_privilege(t.oid, 'SELECT')
                ORDER BY t.relname, c.attnum
                """,
                (self._schema,),
            )
            tables: dict[str, list[Column]] = {}
            for table, column, data_type, nullable in rows:
                tables.setdefault(table, []).append(Column(column, data_type, nullable))
        return [Dataset(self._schema, table, tuple(columns)) for table, columns in tables.items()]

    def count_rows(self, table: str, partition_column: str, partition_date: date) -> int:
        query = sql.SQL("SELECT count(*) FROM {} WHERE {} = %s").format(
            sql.Identifier(self._schema, table), sql.Identifier(partition_column)
        )
        with self._connect() as connection:
            row = connection.execute(query, (partition_date,)).fetchone()
            if row is None:
                raise SourceError("source_query_failed")
            return int(row[0])
