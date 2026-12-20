CREATE TABLE IF NOT EXISTS cdr_records (
    id          BIGSERIAL PRIMARY KEY,
    caller      TEXT        NOT NULL,
    receiver    TEXT        NOT NULL,
    duration    INTEGER     NOT NULL CHECK (duration >= 0),
    started_at  TIMESTAMPTZ,
    tower_id    TEXT,
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_cdr_caller   ON cdr_records (caller);
CREATE INDEX IF NOT EXISTS idx_cdr_receiver ON cdr_records (receiver);
CREATE INDEX IF NOT EXISTS idx_cdr_started  ON cdr_records (started_at);
