import threading
import unittest

from course_waitlist.service import CourseWaitlistService, Learner


class EnrollmentTests(unittest.TestCase):
    def setUp(self):
        self.service = CourseWaitlistService(2, {"INTRO"})
        self.a = Learner("A", frozenset({"INTRO"}))
        self.b = Learner("B", frozenset({"INTRO"}))
        self.c = Learner("C", frozenset({"INTRO"}))

    def test_enroll_with_available_capacity(self):
        result = self.service.enroll(self.a)
        self.assertEqual(result.status, "enrolled")
        self.assertEqual(self.service.snapshot()["enrolled"], ["A"])

    def test_full_course_adds_eligible_learner_to_waitlist(self):
        self.service.enroll(self.a)
        self.service.enroll(self.b)
        result = self.service.enroll(self.c)
        self.assertEqual(result.status, "waitlisted")
        self.assertEqual(self.service.snapshot()["waitlist"], ["C"])

    def test_duplicate_request_does_not_create_duplicate(self):
        self.service.enroll(self.a)
        result = self.service.enroll(self.a)
        self.assertEqual(result.status, "duplicate")
        self.assertEqual(self.service.snapshot()["enrolled"], ["A"])

    def test_fifo_promotion(self):
        self.service.enroll(self.a)
        self.service.enroll(self.b)
        self.service.enroll(self.c)
        self.service.drop("A")
        self.assertEqual(self.service.snapshot()["enrolled"], ["B", "C"])
        self.assertEqual(self.service.snapshot()["waitlist"], [])

    def test_prerequisite_failure_prevents_enrollment(self):
        result = self.service.enroll(Learner("X", frozenset()))
        self.assertEqual(result.status, "ineligible")
        self.assertEqual(self.service.snapshot()["enrolled"], [])
        self.assertEqual(self.service.snapshot()["waitlist"], [])

    def test_ineligible_waitlisted_candidate_is_skipped_and_retained(self):
        # Simulate eligibility changing after initial waitlist placement.
        self.service.enroll(self.a)
        self.service.enroll(self.b)
        self.service.enroll(self.c)
        self.service._learners["C"] = Learner("C", frozenset())
        result = self.service.drop("A")
        self.assertEqual(result.promoted_learner_id, None)
        self.assertEqual(self.service.snapshot()["waitlist"], ["C"])
        self.assertEqual(self.service.snapshot()["enrolled"], ["B"])

    def test_invalid_and_repeated_drops_are_safe(self):
        self.assertEqual(self.service.drop("").status, "invalid")
        self.service.enroll(self.a)
        self.assertEqual(self.service.drop("missing").status, "not_found")
        self.assertEqual(self.service.drop("A").status, "dropped")
        self.assertEqual(self.service.drop("A").status, "not_found")
        self.assertEqual(self.service.snapshot()["enrolled"], [])

    def test_cannot_drop_waitlisted_learner_as_enrolled(self):
        self.service.enroll(self.a)
        self.service.enroll(self.b)
        self.service.enroll(self.c)
        self.assertEqual(self.service.drop("C").status, "not_enrolled")
        self.assertEqual(self.service.snapshot()["waitlist"], ["C"])

    def test_capacity_must_be_non_negative_integer(self):
        with self.assertRaises(ValueError):
            CourseWaitlistService(-1)


class ConcurrencyTests(unittest.TestCase):
    def test_concurrent_enrollments_never_exceed_capacity_or_duplicate(self):
        service = CourseWaitlistService(5)
        barrier = threading.Barrier(21)
        results = []
        result_lock = threading.Lock()

        def worker(i):
            learner = Learner(f"L{i:02d}")
            barrier.wait()
            result = service.enroll(learner)
            with result_lock:
                results.append(result.status)

        threads = [threading.Thread(target=worker, args=(i,)) for i in range(20)]
        for thread in threads:
            thread.start()
        barrier.wait()
        for thread in threads:
            thread.join()

        state = service.snapshot()
        self.assertEqual(len(state["enrolled"]), 5)
        self.assertEqual(len(state["waitlist"]), 15)
        self.assertEqual(len(set(state["enrolled"] + state["waitlist"])), 20)
        self.assertEqual(results.count("enrolled"), 5)
        self.assertEqual(results.count("waitlisted"), 15)


if __name__ == "__main__":
    unittest.main()
