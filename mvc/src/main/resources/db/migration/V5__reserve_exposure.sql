CREATE TABLE reserve_exposure (
 id uuid PRIMARY KEY,
 learner_id uuid NOT NULL REFERENCES learner_profile(id),
 reserve_id varchar(64) NOT NULL,
 issued_at timestamptz NOT NULL,
 answer varchar(2000),
 correct boolean,
 submitted_at timestamptz,
 UNIQUE(learner_id,reserve_id),
 CHECK ((answer IS NULL AND correct IS NULL AND submitted_at IS NULL) OR (answer IS NOT NULL AND correct IS NOT NULL AND submitted_at IS NOT NULL))
);
CREATE INDEX ix_reserve_owner ON reserve_exposure(learner_id,issued_at);
