from course_video_generator.models import CoursePlan, HighlightCue, Slide
import unittest


class ModelTests(unittest.TestCase):
    def test_course_plan_validation_accepts_sequential_slides(self):
        plan = CoursePlan(
            course_title="Demo",
            audience="Learners",
            learning_objectives=["Learn the flow"],
            slides=[
                Slide(
                    slide_number=1,
                    title="Intro",
                    layout="title_and_bullets",
                    bullet_points=["One key idea"],
                    speaker_script="This speaker script has enough detail for narration.",
                    highlight_cues=[
                        HighlightCue(start_ratio=0.0, end_ratio=0.5, target="bullet_1", label="One key idea")
                    ],
                )
            ],
        )

        plan.validate()

    def test_course_plan_validation_rejects_bad_slide_numbers(self):
        plan = CoursePlan(
            course_title="Demo",
            audience="Learners",
            learning_objectives=["Learn the flow"],
            slides=[
                Slide(
                    slide_number=2,
                    title="Intro",
                    layout="title_and_bullets",
                    bullet_points=["One key idea"],
                    speaker_script="This speaker script has enough detail for narration.",
                )
            ],
        )

        with self.assertRaisesRegex(ValueError, "sequential"):
            plan.validate()


if __name__ == "__main__":
    unittest.main()
