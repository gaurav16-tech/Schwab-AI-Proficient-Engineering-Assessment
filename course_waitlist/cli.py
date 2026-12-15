"""Small command-line walkthrough of the course waitlist service."""
from .service import CourseWaitlistService, Learner


def main():
    service = CourseWaitlistService(capacity=2, required_prerequisites={"INTRO"})
    learners = [
        Learner("L001", frozenset({"INTRO"})),
        Learner("L002", frozenset({"INTRO"})),
        Learner("L003", frozenset({"INTRO"})),
    ]
    for learner in learners:
        print(f"{learner.learner_id}: {service.enroll(learner)}")
    print("Before drop:", service.snapshot())
    print("Drop L001:", service.drop("L001"))
    print("After drop:", service.snapshot())


if __name__ == "__main__":
    main()
