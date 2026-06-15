import unittest

from course_video_generator.models import Slide, VisualSpec
from course_video_generator.slides.pptx_renderer import _ranking_items, _visual_items


class PptxRendererTests(unittest.TestCase):
    def test_visual_items_with_details_prefers_bullet_detail_pairs(self):
        slide = Slide(
            slide_number=1,
            title="Comparison",
            layout="comparison",
            bullet_points=["Tier one", "Tier two", "Tier three", "Tier four"],
            detail_points=["Revenue drivers", "Business support", "Operations", "Company-specific focus"],
            speaker_script="This speaker script has enough detail for narration.",
            visual=VisualSpec(type="comparison_table", items=["Tier 1", "Tier 2", "Tier 3"]),
        )

        items = _visual_items(slide, max_items=4, combine_details=True)

        self.assertEqual(len(items), 4)
        self.assertIn("Revenue drivers", items[0])
        self.assertIn("Company-specific focus", items[3])

    def test_ranking_items_do_not_include_detail_points(self):
        slide = Slide(
            slide_number=1,
            title="Ranking",
            layout="ranking",
            bullet_points=["Tier one", "Tier two", "Tier three", "Tier four"],
            detail_points=["Revenue drivers", "Business support", "Operations", "Company-specific focus"],
            speaker_script="This speaker script has enough detail for narration.",
            visual=VisualSpec(type="ranking", items=["Tier 1", "Tier 2", "Tier 3"]),
        )

        items = _ranking_items(slide, max_items=4)

        self.assertEqual(items, ["Tier one", "Tier two", "Tier three", "Tier four"])


if __name__ == "__main__":
    unittest.main()
