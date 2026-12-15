# Course Waitlist Assessment

A bounded implementation of enrollment, dropping, and FIFO waitlist promotion for one course offering.

## Requirements
- Python 3.10+
- No third-party dependencies

## Run the demo
From this directory:

```bash
python -m course_waitlist.cli
```

## Run automated tests

```bash
python -m unittest discover -s tests -v
```

## Design and policy
See [DESIGN.md](DESIGN.md) for service boundaries, invariants, eligibility assumptions, queue behavior, and concurrency choices.

## AI use and verification
See [AI_USE.md](AI_USE.md) for the prompt record, review decisions, and verification evidence.

## Known limitations
This is an in-memory single-process prototype. State is lost on restart and the lock does not coordinate multiple processes or machines. See DESIGN.md.
