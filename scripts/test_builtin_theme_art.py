"""Offline regression checks for optional theme PNGs and built-in lesson artwork.

Run from the repository root with: python scripts/test_builtin_theme_art.py
"""
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'math-video'), str(ROOT / 'science-video')]
from math_video import assets as math_assets, builtin_art as math_art, renderer as math_renderer
from math_video.storyboard import plan_math
from science_video import assets as science_assets, builtin_art as science_art, renderer as science_renderer
from science_video.lessons import build_topic


class BuiltinThemeArtTests(unittest.TestCase):
    def test_standalone_art_modules_match(self):
        self.assertEqual(Path(math_art.__file__).read_bytes(), Path(science_art.__file__).read_bytes())

    def test_every_theme_and_pose_is_deterministic_and_transparent(self):
        themes = set()
        for theme in math_art.THEMES:
            background = math_art.draw_background(theme, 960, 540)
            self.assertEqual((background.mode, background.size), ('RGBA', (960, 540)))
            self.assertEqual(background.getchannel('A').getextrema(), (255, 255))
            self.assertEqual(background.tobytes(), math_art.draw_background(theme).tobytes())
            self.assertGreater(len(background.convert('RGB').getcolors(960*540)), 20)
            themes.add(hashlib.sha256(background.tobytes()).hexdigest())
            poses = set()
            for pose in math_art.POSES:
                im = math_art.draw_mascot(theme, pose)
                self.assertEqual((im.mode, im.size), ('RGBA', (400, 480)))
                self.assertEqual(im.getchannel('A').getextrema(), (0, 255))
                left, top, right, bottom = im.getchannel('A').getbbox()
                self.assertTrue(0 < left < right < 400 and 0 < top < bottom < 480)
                self.assertEqual(im.tobytes(), math_art.draw_mascot(theme, pose).tobytes())
                poses.add(hashlib.sha256(im.tobytes()).hexdigest())
            self.assertEqual(len(poses), 4)
        self.assertEqual(len(themes), 4)

    def test_all_background_and_character_choices_render_without_files(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            with patch.object(math_renderer, 'ASSETS', root):
                for background in math_assets.THEMES:
                    scene = plan_math('21+35', '', background)['scenes'][0]
                    science_scene = build_topic('2-PS1-1')['scenes'][0]
                    for character in math_assets.THEMES:
                        renderers = [math_renderer.Renderer(background, character, 480, 270),
                                     science_renderer.CatalogRenderer(background, character, 480, 270, asset_root=root)]
                        for renderer, frame_scene in zip(renderers, [scene, science_scene]):
                            self.assertEqual(set(renderer.poses), set(math_art.POSES))
                            frame = renderer.frame(21, 35, frame_scene, .5, 1)
                            self.assertEqual((frame.mode, frame.size), ('RGB', (480, 270)))
                            self.assertGreater(len(frame.getcolors(480*270)), 100)
            self.assertEqual(list(root.iterdir()), [])

    def test_missing_optional_art_warns_and_strict_validation_rejects(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            with patch.object(math_assets, 'ASSETS', root):
                self.assertIn('built-in', math_assets.validate_assets()[0])
                with self.assertRaisesRegex(ValueError, 'missing theme assets'):
                    math_assets.validate_assets(strict=True)
            self.assertIn('built-in', science_assets.validate_assets(root)[0])
            with self.assertRaisesRegex(ValueError, 'missing theme assets'):
                science_assets.validate_assets(root, strict=True)

    def test_existing_pngs_override_builtins(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            theme = root / 'dino_space'
            theme.mkdir()
            Image.new('RGBA', (40, 30), (201, 12, 84, 255)).save(theme / 'background.png')
            for pose in math_art.POSES:
                im = Image.new('RGBA', (40, 50))
                im.paste((18, 142, 73, 255), (10, 10, 30, 40))
                im.save(theme / (pose + '.png'))
            with patch.object(math_renderer, 'ASSETS', root):
                renderers = [math_renderer.Renderer('dino_space', 'dino_space', 480, 270),
                             science_renderer.Renderer('dino_space', 'dino_space', 480, 270, asset_root=root)]
            for renderer in renderers:
                self.assertEqual(renderer.bg.getpixel((240, 135)), (201, 12, 84, 255))
                for im in renderer.poses.values():
                    self.assertEqual(im.getpixel((im.width//2, im.height//2)), (18, 142, 73, 255))

    def test_corrupt_supplied_png_is_not_silently_replaced(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            theme = root / 'dino_space'
            theme.mkdir()
            (theme / 'background.png').write_bytes(b'not a PNG')
            with patch.object(math_renderer, 'ASSETS', root):
                with self.assertRaises(OSError):
                    math_renderer.Renderer('dino_space', 'dino_space')
            with self.assertRaises(OSError):
                science_renderer.Renderer('dino_space', 'dino_space', asset_root=root)

    def test_zip_path_and_size_bounds_remain_enforced(self):
        for name, expected in [('../dino_space/idle.png', 'Unsafe ZIP'), ('dino_space/idle.png', 'size limit')]:
            payload = io.BytesIO()
            with zipfile.ZipFile(payload, 'w') as archive:
                archive.writestr(name, b'x')
            entry = zipfile.ZipInfo(name)
            entry.file_size = 50_000_001
            with tempfile.TemporaryDirectory() as folder:
                root = Path(folder)
                with patch.object(zipfile.ZipFile, 'infolist', return_value=[entry]):
                    with self.assertRaisesRegex(ValueError, expected):
                        math_assets._import_assets({'pack.zip': payload.getvalue()}, root)
                    with self.assertRaisesRegex(ValueError, expected):
                        science_assets._import_assets({'pack.zip': payload.getvalue()}, root, root)
                self.assertEqual(list(root.iterdir()), [])

    def test_incomplete_explicit_zip_remains_strict(self):
        payload = io.BytesIO()
        png = io.BytesIO()
        Image.new('RGBA', (5, 5), 'red').save(png, format='PNG')
        with zipfile.ZipFile(payload, 'w') as archive:
            archive.writestr('dino_space/idle.png', png.getvalue())
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            with patch.object(math_assets, 'ASSETS', root):
                with self.assertRaisesRegex(ValueError, 'missing theme assets'):
                    math_assets.import_assets({'pack.zip': payload.getvalue()})
            with self.assertRaisesRegex(ValueError, 'missing theme assets'):
                science_assets.import_assets({'pack.zip': payload.getvalue()}, root)
            self.assertEqual(list(root.iterdir()), [])

    def test_complete_compatible_png_fixture_imports(self):
        payload = io.BytesIO()
        png = io.BytesIO()
        Image.new('RGBA', (5, 5), 'red').save(png, format='PNG')
        with zipfile.ZipFile(payload, 'w') as archive:
            for theme in math_art.THEMES:
                for name in ('background', *math_art.POSES):
                    archive.writestr(f'{theme}/{name}.png', png.getvalue())
        for module in (math_assets, science_assets):
            with tempfile.TemporaryDirectory() as folder:
                root = Path(folder)
                if module is math_assets:
                    with patch.object(math_assets, 'ASSETS', root):
                        warnings = module.import_assets({'pack.zip': payload.getvalue()})
                else:
                    warnings = module.import_assets({'pack.zip': payload.getvalue()}, root)
                self.assertEqual(len(list(root.glob('*/*.png'))), 20)
                self.assertTrue(any('identical' in message for message in warnings))

    def test_mislabeled_provided_images_rejected_before_copy(self):
        payload = io.BytesIO()
        jpeg = io.BytesIO()
        Image.new('RGB', (5, 5), 'red').save(jpeg, format='JPEG')
        with zipfile.ZipFile(payload, 'w') as archive:
            archive.writestr('dino_space/background.png', jpeg.getvalue())
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            with patch.object(math_assets, 'ASSETS', root):
                with self.assertRaisesRegex(ValueError, 'Expected a PNG'):
                    math_assets.import_assets({'pack.zip': payload.getvalue()})
            with self.assertRaisesRegex(ValueError, 'Expected a PNG'):
                science_assets.import_assets({'pack.zip': payload.getvalue()}, root)
            self.assertEqual(list(root.iterdir()), [])

    def test_teaching_and_answer_plans_match_prechange_fixtures(self):
        fixtures = {
            ('21+35', ''): '102c964e9ae3aa6bc1b7da7e4eeea8966ebd2589c086d9e116bdb0cad4e9a0d3',
            ('21+35', '55'): '15be0a05054c29a7ac2c4b7bd1664517ac6e9c11ed1882d057fd6bde619d425d',
            ('21+35', '56'): 'f299adda2c3161f366bfed5709a0663ef7b9bcb3eb2ffca85e7cb79807038846',
            ('42-16', ''): '6768ea26d6d08af5a517f384b7278c29c753bbc83bb701cdd796b24664980be4',
        }
        for (expression, answer), expected in fixtures.items():
            plan = plan_math(expression, answer, 'dino_space')
            self.assertEqual(hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest(), expected)
        for response, expected in {
            'Teaching': '29dd25cf09cf560227b2f6c34863e14fe1e23bf04447b3e13cb31fabfdfbc690',
            'Correct answer': '600255b4e621b1f342b73e3c7de362b8382370d31436e6131b4ada247c2718ce',
            'Incorrect answer': '9a30a1e403bc796213c2930834bd7633c4a7f2b625d4280fabafebb8d1fd45c7',
        }.items():
            plan = build_topic('2-PS1-1', response)
            self.assertEqual(hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest(), expected)


if __name__ == '__main__':
    unittest.main(verbosity=2)
