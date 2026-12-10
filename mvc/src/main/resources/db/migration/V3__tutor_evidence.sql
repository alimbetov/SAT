ALTER TABLE learner_profile ADD COLUMN tutor_mode varchar(16) NOT NULL DEFAULT 'standard'
    CHECK (tutor_mode IN ('standard','junior','senior'));
ALTER TABLE learning_attempt ADD COLUMN assistance integer CHECK (assistance BETWEEN 0 AND 3);
CREATE TABLE tutor_pending_hint (
    id uuid PRIMARY KEY,
    learner_id uuid NOT NULL REFERENCES learner_profile(id),
    question_id varchar(160) NOT NULL,
    depth integer NOT NULL CHECK (depth BETWEEN 1 AND 3),
    UNIQUE (learner_id, question_id)
);
