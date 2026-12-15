# Design Specification

## Scope and service boundary
The implementation covers one course offering only. `CourseWaitlistService` owns capacity, enrollment, waitlist, eligibility checks, drops, and promotion. The CLI is a demonstration adapter; there is no frontend, catalog, identity integration, payment flow, or database.

## Data model
- `Learner`: immutable learner ID and set of completed prerequisite identifiers.
- `CourseWaitlistService`: fixed capacity, required prerequisite set, learner lookup, ordered enrolled IDs, ordered waitlist IDs, and a re-entrant lock.
- Enrollment and drop methods return small result objects with stable status values and human-readable messages.

## Assumptions and policy
1. One service instance represents one offering.
2. Learner IDs are unique within that offering.
3. A learner is eligible when their completed prerequisite set contains every required prerequisite.
4. A learner who fails the prerequisite check at enrollment is rejected and is not stored.
5. If a previously waitlisted learner becomes ineligible before promotion, that learner is skipped for that promotion cycle and remains in the waitlist at the same relative position. The first eligible learner later in the queue is promoted.
6. Prerequisite completion is supplied by the caller; this prototype does not integrate with a student information system.
7. Capacity is fixed and must be a non-negative integer.

## Invariants
- Enrolled count never exceeds capacity.
- An ID appears at most once across enrolled and waitlisted collections.
- Enrolled and waitlisted collections are disjoint.
- Every accepted learner is represented in exactly one of those collections.
- Promotion only moves an eligible learner from waitlist to enrolled.
- A rejected, duplicate, invalid, or repeated request does not mutate state.

## Workflow
### Enroll
Validate learner input, reject an existing ID, verify prerequisites, then enroll if a seat is available; otherwise append to the end of the waitlist.

### Drop and promotion
Only an enrolled learner can be dropped. Remove that learner, then scan the waitlist from oldest to newest. Promote the first currently eligible learner. Ineligible candidates remain in queue order. If none is eligible, the seat remains open.

## Concurrency and persistence
A `threading.RLock` protects each state-changing operation and snapshots. This makes operations atomic among threads sharing this service instance. It is intentionally not a distributed lock and does not provide multi-process or multi-host coordination. The prototype uses in-memory collections; restart loses state. A production implementation would use a database transaction, unique constraints for offering/learner membership, and row-level or offering-level locking around drop-plus-promotion.

## Tradeoffs and follow-up risks
- The service uses a simple list scan for promotion, O(n) in waitlist length; appropriate for a bounded prototype.
- Eligibility can change only when the caller supplies a refreshed learner record; no external prerequisite source is queried.
- No cancellation audit history, waitlist expiry, notification, or administrative override is included.
- The in-memory store is not durable and is not suitable for multiple application instances.
