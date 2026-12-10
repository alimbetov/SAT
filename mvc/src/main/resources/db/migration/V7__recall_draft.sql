CREATE TABLE recall_draft (
    learner_id uuid NOT NULL REFERENCES learner_profile(id),
    question_id varchar(160) NOT NULL,
    locale varchar(2) NOT NULL CHECK (locale IN ('ru','kk','en')),
    parent_attempt_id uuid NOT NULL REFERENCES learning_attempt(id),
    draft varchar(2000) NOT NULL CHECK (length(btrim(draft)) > 0),
    updated_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (learner_id, question_id, locale)
);
CREATE INDEX ix_recall_draft_recent ON recall_draft(learner_id, updated_at DESC);
