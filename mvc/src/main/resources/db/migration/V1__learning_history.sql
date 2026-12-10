CREATE TABLE learner_profile (
    id uuid PRIMARY KEY,
    token_hash varchar(64) NOT NULL UNIQUE,
    created_at timestamptz NOT NULL
);
CREATE TABLE learning_attempt (
    id uuid PRIMARY KEY,
    learner_id uuid NOT NULL REFERENCES learner_profile(id),
    submission_id uuid NOT NULL,
    bank_id varchar(16) NOT NULL,
    question_id varchar(160) NOT NULL,
    question_number integer NOT NULL CHECK (question_number > 0),
    answer varchar(2000) NOT NULL,
    correct boolean NOT NULL,
    first_attempt boolean NOT NULL,
    submitted_at timestamptz NOT NULL,
    CONSTRAINT uq_attempt_submission UNIQUE (learner_id, submission_id)
);
CREATE UNIQUE INDEX uq_first_attempt ON learning_attempt(learner_id, question_id) WHERE first_attempt;
CREATE INDEX ix_attempt_history ON learning_attempt(learner_id, submitted_at DESC, id DESC);
CREATE INDEX ix_attempt_question ON learning_attempt(learner_id, question_id);
