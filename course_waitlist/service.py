"""Single-offering enrollment and FIFO waitlist service.

The service is deliberately small: one offering, in-memory state, and a
thread lock around each state-changing operation.
"""
from dataclasses import dataclass
from threading import RLock
from typing import Dict, List, Set


@dataclass(frozen=True)
class Learner:
    learner_id: str
    completed_prerequisites: frozenset[str] = frozenset()


@dataclass(frozen=True)
class EnrollmentResult:
    status: str
    message: str


@dataclass(frozen=True)
class DropResult:
    status: str
    message: str
    promoted_learner_id: str | None = None


class CourseWaitlistService:
    def __init__(self, capacity: int, required_prerequisites: Set[str] | None = None):
        if not isinstance(capacity, int) or isinstance(capacity, bool) or capacity < 0:
            raise ValueError("capacity must be a non-negative integer")
        self.capacity = capacity
        self.required_prerequisites = frozenset(required_prerequisites or set())
        self._learners: Dict[str, Learner] = {}
        self._enrolled: List[str] = []
        self._waitlist: List[str] = []
        self._lock = RLock()

    def _is_eligible(self, learner: Learner) -> bool:
        return self.required_prerequisites.issubset(learner.completed_prerequisites)

    def enroll(self, learner: Learner) -> EnrollmentResult:
        if not isinstance(learner, Learner) or not learner.learner_id.strip():
            return EnrollmentResult("invalid", "A valid learner with a non-empty ID is required.")

        with self._lock:
            if learner.learner_id in self._learners:
                return EnrollmentResult("duplicate", "Learner is already enrolled or waitlisted.")
            if not self._is_eligible(learner):
                return EnrollmentResult("ineligible", "Learner has not satisfied all prerequisites.")

            self._learners[learner.learner_id] = learner
            if len(self._enrolled) < self.capacity:
                self._enrolled.append(learner.learner_id)
                self._assert_invariants()
                return EnrollmentResult("enrolled", "Enrollment confirmed.")

            self._waitlist.append(learner.learner_id)
            self._assert_invariants()
            return EnrollmentResult("waitlisted", "Course is full; learner added to the waitlist.")

    def drop(self, learner_id: str) -> DropResult:
        if not isinstance(learner_id, str) or not learner_id.strip():
            return DropResult("invalid", "A non-empty learner ID is required.")

        with self._lock:
            if learner_id not in self._enrolled:
                if learner_id in self._waitlist:
                    return DropResult("not_enrolled", "Learner is waitlisted, not enrolled.")
                return DropResult("not_found", "Learner is not enrolled in this offering.")

            self._enrolled.remove(learner_id)
            self._learners.pop(learner_id, None)
            promoted = self._promote_first_eligible()
            self._assert_invariants()
            if promoted:
                return DropResult("dropped_promoted", f"Learner dropped; {promoted} promoted.", promoted)
            return DropResult("dropped", "Learner dropped; no eligible waitlisted learner was available.")

    def _promote_first_eligible(self) -> str | None:
        # Ineligible entries are skipped but retained in their original queue order.
        for index, learner_id in enumerate(self._waitlist):
            learner = self._learners[learner_id]
            if self._is_eligible(learner):
                self._waitlist.pop(index)
                self._enrolled.append(learner_id)
                return learner_id
        return None

    def snapshot(self) -> dict:
        """Return a defensive copy of the current state."""
        with self._lock:
            return {
                "capacity": self.capacity,
                "enrolled": list(self._enrolled),
                "waitlist": list(self._waitlist),
            }

    def _assert_invariants(self) -> None:
        assert len(self._enrolled) <= self.capacity
        assert len(set(self._enrolled)) == len(self._enrolled)
        assert len(set(self._waitlist)) == len(self._waitlist)
        assert not (set(self._enrolled) & set(self._waitlist))
        assert set(self._enrolled + self._waitlist) == set(self._learners)
