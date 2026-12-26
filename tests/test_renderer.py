import unittest
from engine.renderer import draw_frame
from engine.story import STORY
from main import validate_story, scene_at

class RendererTests(unittest.TestCase):
    def test_story_covers_sixty_seconds_without_gaps(self):
        validate_story(STORY, 60)

    def test_scene_boundaries(self):
        self.assertEqual(scene_at(0, STORY["scenes"])["place"], "village")
        self.assertEqual(scene_at(15, STORY["scenes"])["place"], "fields")
        self.assertEqual(scene_at(32, STORY["scenes"])["place"], "hill")
        self.assertEqual(scene_at(48, STORY["scenes"])["place"], "sunset")

    def test_invalid_story_gap_is_rejected(self):
        broken = {"scenes":[{"start":0,"end":5},{"start":6,"end":10}]}
        with self.assertRaises(ValueError):
            validate_story(broken, 10)

    def test_frame_size_and_rgb_mode(self):
        frame = draw_frame(2.5, 540, 960, STORY["scenes"][0], STORY["character"])
        self.assertEqual(frame.size, (540,960))
        self.assertEqual(frame.mode, "RGB")

if __name__ == "__main__":
    unittest.main()
