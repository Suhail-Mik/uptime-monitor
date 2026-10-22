CREATE TABLE targets (
    id          SERIAL PRIMARY KEY,
    name        TEXT NOT NULL,
    check_type  TEXT NOT NULL CHECK (check_type IN ('http','tcp','dns','ping')),
    address     TEXT NOT NULL,
    port        INT,
    enabled     BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE check_results (
    id           BIGSERIAL PRIMARY KEY,
    target_id    INT NOT NULL REFERENCES targets(id),
    checked_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
    success      BOOLEAN NOT NULL,
    latency_ms   NUMERIC(10,2),
    status_code  INT,
    error        TEXT
);

CREATE INDEX idx_results_target_time ON check_results (target_id, checked_at DESC);

INSERT INTO targets (name, check_type, address, port) VALUES
    ('Google',         'http', 'https://www.google.com', NULL),
    ('GitHub',         'http', 'https://github.com',     NULL),
    ('Cloudflare DNS', 'tcp',  '1.1.1.1',                53);
