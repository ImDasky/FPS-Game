BEGIN;
DO $$ BEGIN
  EXECUTE format('REVOKE ALL ON DATABASE %I FROM PUBLIC', current_database());
END $$;
CREATE TABLE control (id boolean PRIMARY KEY CHECK (id), paused boolean NOT NULL);
INSERT INTO control VALUES (true,true);
CREATE TABLE tasks (
  asset text PRIMARY KEY, lane text NOT NULL, state text NOT NULL,
  owner_id text, lease_id uuid UNIQUE, expires timestamptz,
  CHECK ((state='CLAIMED') = (lease_id IS NOT NULL)),
  CHECK ((owner_id IS NULL) = (lease_id IS NULL)),
  CHECK ((expires IS NULL) = (lease_id IS NULL))
);
CREATE TABLE events (
  occurred timestamptz NOT NULL DEFAULT clock_timestamp(), asset text NOT NULL,
  actor text NOT NULL, lease_id uuid NOT NULL, action text NOT NULL
);
-- Internal operator interface. Workers must never receive database credentials.
CREATE FUNCTION take_job(actor text, department text) RETURNS SETOF tasks LANGUAGE plpgsql AS $$
DECLARE job tasks;
BEGIN
  IF actor IS NULL OR btrim(actor)='' THEN RAISE EXCEPTION 'Missing worker'; END IF;
  IF (SELECT paused FROM control WHERE id FOR SHARE) IS DISTINCT FROM false THEN RETURN; END IF;
  SELECT * INTO job FROM tasks WHERE state='READY' AND lane=department
    ORDER BY asset LIMIT 1 FOR UPDATE SKIP LOCKED;
  IF NOT FOUND THEN RETURN; END IF;
  UPDATE tasks SET state='CLAIMED', owner_id=actor, lease_id=gen_random_uuid(),
    expires=clock_timestamp()+interval '30 minutes' WHERE asset=job.asset RETURNING * INTO job;
  INSERT INTO events(asset,actor,lease_id,action) VALUES(job.asset,actor,job.lease_id,'CLAIM');
  RETURN NEXT job;
END;
$$;
CREATE FUNCTION heartbeat(worker text, ticket uuid) RETURNS boolean LANGUAGE sql AS $$
  WITH changed AS (
    UPDATE tasks SET expires=clock_timestamp()+interval '30 minutes'
      WHERE owner_id=worker AND lease_id=ticket AND state='CLAIMED' AND expires>clock_timestamp()
      RETURNING asset
  ) SELECT EXISTS (SELECT FROM changed);
$$;
-- Expiry requires human recovery, never silently reassign an artist's work.
CREATE VIEW needs_recovery AS SELECT * FROM tasks WHERE state='CLAIMED' AND expires<=now();
COMMIT;
