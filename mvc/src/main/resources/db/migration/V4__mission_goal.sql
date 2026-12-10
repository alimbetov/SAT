ALTER TABLE learner_profile ADD COLUMN mission_goal integer NOT NULL DEFAULT 5 CHECK (mission_goal IN (5,10,15));
