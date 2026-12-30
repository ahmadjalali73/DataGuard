CREATE SCHEMA sample;

CREATE TABLE sample.orders (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    business_date date NOT NULL
);
CREATE INDEX orders_business_date_idx ON sample.orders (business_date);
CREATE TABLE sample.private_fixture (id integer PRIMARY KEY);

INSERT INTO sample.orders (business_date)
SELECT DATE '2026-01-01' FROM generate_series(1, 120)
UNION ALL
SELECT DATE '2026-01-02' FROM generate_series(1, 82);

CREATE ROLE demo_reader LOGIN PASSWORD 'local_demo';
ALTER ROLE demo_reader SET default_transaction_read_only = on;
REVOKE ALL ON DATABASE demo FROM PUBLIC;
GRANT CONNECT ON DATABASE demo TO demo_reader;
GRANT USAGE ON SCHEMA sample TO demo_reader;
GRANT SELECT ON sample.orders TO demo_reader;
