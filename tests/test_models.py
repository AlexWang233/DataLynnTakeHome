from course_video_generator.models import CompositionSpec, CoursePlan, HighlightCue, Slide, VisualSpec
from course_video_generator.planning.quality import evaluate_course_plan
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
                columns=["Path", "Strength"],
                rows=[["Path A", "Fast setup"], ["Path B", "More control"]],
            ),
            composition=CompositionSpec(emphasis="split", density="medium", supporting_text_role="caption"),
        )

        slide.validate()

    def test_comparison_table_rows_must_match_bullets(self):
        slide = Slide(
            slide_number=1,
            title="Compare paths",
            layout="comparison",
            bullet_points=["Path A", "Path B", "Path C"],
            speaker_script="This speaker script has enough detail for narration.",
            visual=VisualSpec(
                type="comparison_table",
                columns=["Path", "Strength"],
                rows=[["Path A", "Fast setup"], ["Path B", "More control"]],
            ),
        )

        with self.assertRaisesRegex(ValueError, "rows must align"):
            slide.validate()

    def test_metric_cards_must_match_bullets(self):
        slide = Slide(
            slide_number=1,
            title="Metrics",
            layout="metric_cards",
            bullet_points=["One", "Two", "Three"],
            speaker_script="This speaker script has enough detail for narration.",
            visual=VisualSpec(
                type="metric_cards",
                metrics=[
                    {"value": "1", "label": "One", "context": "First"},
                    {"value": "2", "label": "Two", "context": "Second"},
                ],
            ),
        )

        with self.assertRaisesRegex(ValueError, "cards must align"):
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

    def test_course_plan_from_dict_normalizes_llm_overflow(self):
        plan = CoursePlan.from_dict(
            {
                "course_title": "Demo",
                "audience": "Learners",
                "learning_objectives": ["Learn the flow"],
                "slides": [
                    {
                        "slide_number": 1,
                        "title": "Overflow is normalized",
                        "layout": "ranking",
                        "bullet_points": ["One", "Two", "Three", "Four", "Five"],
                        "detail_points": ["A", "B", "C", "D", "E"],
                        "speaker_script": "This speaker script has enough detail for narration.",
                        "visual": {
                            "type": "ranking",
                            "items": [str(index) for index in range(10)],
                        },
                        "highlight_cues": [
                            {"start_ratio": 0, "end_ratio": 0.2, "target": "bullet_1", "label": "One"},
                            {"start_ratio": 0.2, "end_ratio": 0.4, "target": "bullet_5", "label": "Five"},
                        ],
                    }
                ],
            }
        )

        slide = plan.slides[0]
        self.assertEqual(len(slide.bullet_points), 4)
        self.assertEqual(len(slide.detail_points), 4)
        self.assertEqual(len(slide.visual.items), 8)
        self.assertEqual([cue.target for cue in slide.highlight_cues], ["bullet_1"])

    def test_quality_report_flags_repeated_plain_visuals(self):
        slides = [
            Slide(
                slide_number=index,
                title=f"Topic {index}",
                layout="title_and_bullets",
                bullet_points=["One key idea", "Second point", "Third point", "Fourth point"],
                speaker_script="This speaker script has enough detail for narration.",
                visual=VisualSpec(type="none"),
                composition=CompositionSpec(emphasis="text_first"),
            )
            for index in range(1, 7)
        ]
        plan = CoursePlan(
            course_title="Demo",
            audience="Learners",
            learning_objectives=["Learn the flow"],
            slides=slides,
        )

        report = evaluate_course_plan(plan)

        self.assertFalse(report.passed)
        self.assertTrue(report.warnings)


if __name__ == "__main__":
    unittest.main()
