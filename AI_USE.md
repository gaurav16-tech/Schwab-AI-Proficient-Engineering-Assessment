# AI Prompt and Use Record

## Engineering activity
Used an AI assistant to decompose the assessment into a minimal service, propose a consistent prerequisite/waitlist policy, draft an implementation and focused tests, and review edge cases.

## Prompt record
**Prompt used (assessment-specific):**

> Review the supplied Course Waitlist assessment. Implement one bounded course-offering service with enrollment, dropping, prerequisite checks, duplicate prevention, FIFO waitlist promotion, clear invalid/repeated-drop results, focused automated tests, a design specification, setup instructions, and an AI-use record. Use the permitted in-memory fallback because no starter project is supplied. State a consistent policy for an ineligible learner at the head of the queue and include a practical concurrency test.

**Relevant AI response summary:**
- Use a small Python service with an in-memory store because no starter project was supplied.
- Reject learners who do not meet prerequisites at enrollment.
- When promoting, scan FIFO order and promote the earliest currently eligible learner.
- Skip an ineligible waitlisted learner for that promotion while retaining their queue position.
- Protect state-changing operations with a lock and test concurrent enrollments.

## Review decisions
| AI suggestion | Decision | Review / verification |
|---|---|---|
| Use a minimal in-memory service | Accepted | Matches the assessment's explicit fallback and scope boundary. |
| Reject prerequisite failures at initial enrollment | Accepted | Test verifies no enrollment or waitlist mutation. |
| Skip but retain an ineligible waitlisted learner | Accepted | Policy is stated in DESIGN.md and tested. |
| Use a thread lock for atomic in-process operations | Accepted with limitation | Concurrency test verifies capacity and uniqueness under concurrent enrollment; lock is not distributed. |
| Use a simple FIFO list | Accepted | Tests verify earliest eligible promotion; design records O(n) scan tradeoff. |
| Add a frontend or database | Rejected / not added | Explicitly outside the assessment scope unless required by a starter project. |

## Verification evidence
The implementation includes automated tests for:
- available capacity;
- full capacity and waitlist placement;
- duplicate enrollment;
- FIFO promotion;
- prerequisite failure;
- ineligible waitlist candidate behavior;
- invalid, missing, waitlisted, and repeated drops;
- invalid capacity;
- concurrent enrollment preserving capacity and unique membership.

Run the tests with:

```bash
python -m unittest discover -s tests -v
```

The test suite is the verification mechanism; run it in the target environment before submission and retain the actual terminal output as evidence. No claim is made here that tests have been executed in the recipient's environment.
