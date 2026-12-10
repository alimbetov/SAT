CREATE TABLE transfer_attempt (
    id uuid PRIMARY KEY,
    parent_attempt_id uuid NOT NULL UNIQUE REFERENCES learning_attempt(id),
    answer varchar(2000) NOT NULL,
    correct boolean NOT NULL,
    submitted_at timestamptz NOT NULL
);
