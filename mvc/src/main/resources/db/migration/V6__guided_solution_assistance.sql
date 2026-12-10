ALTER TABLE learning_attempt DROP CONSTRAINT learning_attempt_assistance_check;
ALTER TABLE learning_attempt ADD CONSTRAINT learning_attempt_assistance_check CHECK (assistance BETWEEN 0 AND 4);
ALTER TABLE tutor_pending_hint DROP CONSTRAINT tutor_pending_hint_depth_check;
ALTER TABLE tutor_pending_hint ADD CONSTRAINT tutor_pending_hint_depth_check CHECK (depth BETWEEN 1 AND 4);
