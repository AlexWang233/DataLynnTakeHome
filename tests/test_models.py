from course_video_generator.models import CoursePlan, HighlightCue, Slide, VisualSpec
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

    def test_slide_accepts_structured_visual_spec(self):
        slide = Slide(
            slide_number=1,
            title="Compare paths",
            layout="comparison",
            bullet_points=["Path A", "Path B"],
            detail_points=["Fast setup", "More control"],
            speaker_script="This speaker script has enough detail for narration.",
            visual=VisualSpec(
                type="comparison_table",
                title="Paths",
                items=["Path A: Fast setup", "Path B: More control"],
            ),
        )

        slide.validate()

    def test_course_plan_from_dict_defaults_missing_visual(self):
        plan = CoursePlan.from_dict(
            {
                "course_title": "Demo",
                "audience": "Learners",
                "learning_objectives": ["Learn the flow"],
                "slides": [
                    {
                        "slide_number": 1,
                        "title": "Intro",
                        "layout": "title_and_bullets",
                        "bullet_points": ["One key idea"],
                        "speaker_script": "This speaker script has enough detail for narration.",
                        "highlight_cues": [],
                    }
                ],
            }
        )

        self.assertEqual(plan.slides[0].visual.type, "none")

    def test_visual_spec_rejects_unknown_type(self):
        slide = Slide(
            slide_number=1,
            title="Intro",
            layout="title_and_bullets",
            bullet_points=["One key idea"],
            speaker_script="This speaker script has enough detail for narration.",
            visual=VisualSpec(type="unsupported"),
        )

        with self.assertRaisesRegex(ValueError, "visual type"):
            slide.validate()


if __name__ == "__main__":
    unittest.main()
