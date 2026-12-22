# Working forms

Use one form per unit indicated. The sample JSON covers reference records and questions. Production records such as consent and camera data stay in appropriate project storage. Use pointers here instead of copying private data.

## 1 · One commission

- Brief ID, revision, lead, expected budget, deadline, review date
- Consumer ID and revision, requested action, decision this changes, hard stop versus exploratory use
- Game moment, screen region, project view IDs, target device, display settings, movement and occlusion
- World state, exclusions, approved variation, risk of false detail
- Question ID, unit, accepted evidence types, required independent origins and definition of independence
- Match criteria, contrary evidence to seek, smallest missing observation, fallback owner
- Allowed access routes, worker environment, approved tool and output location

## 2 · One acquisition or search session

- Session, operator, time zone, time, equipment or search service, access record, subject and target IDs
- Query, aliases, constraints, repository, origin candidate, hit and reject reasons, gap after this round
- Field or media session details, clock offset, device, lens, audio format, gain, processing, color profile, light, weather and surface state
- Expected sequence numbers, matched controls, other views of the same specimen, IDs of unrelated controls
- Original counts, approved storage locations, readable copies, skipped shots, reshoot decision, operator check

## 3 · One observation

- Unique ID, question ID, source ID and revision, source group, literal subject label and normalized path
- Original location, section or image region, timing or geometry selection, parent pointer and orientation
- Observation, basis, conflicting reading, probable explanation, next discriminating test
- Raw numeric value, unit and definition. For measured claims use a quantity object with value, unit, uncertainty, method and check.
- For calibrated observations use chart, profile, illumination and process fields. For an engine test use build, test_record, views and result. Verify the result satisfies the requested threshold separately.
- Limits, image or audio defects, unverified attributes, review state, review date, author and reviewer IDs
- File-level use, original credit, terms locator, allowed actions, storage scope, restrictions, renewal date and withdrawal owner

## 4 · One review or rejection

- Observation and source revisions, exact question, reviewer identity and original independent reading
- Reproduced value, natural variation, estimated error, claim-dependent tolerance and outcome
- Test for duplicate origins, different objects, views, dates, named convention, lighting, editing or generated material
- Disposition and reason. For a rejected use, record the narrower purpose that remains viable.
- Next action, assigned owner, due date and link to new evidence or design exception

## 5 · One release

- Release ID, brief revision, reviewer decision, included source and observation versions, exact permitted action
- Consumer and downstream part IDs, blocked siblings and explicit assumptions
- One approved comparison, one forbidden near-match, one hidden transfer test, expected results
- Where to find the original, who can open it, attribution, recheck conditions and rollback revision
- Test one source withdrawal and record which uses remain valid
