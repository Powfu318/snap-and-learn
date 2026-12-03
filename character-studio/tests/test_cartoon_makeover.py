"""Offline contract checks. Real-model development examples are separate evidence."""
import base64
import importlib.util
from io import BytesIO
import json
from pathlib import Path
import threading
import time
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from PIL import Image, ImageDraw
from lesson_video.cartoon_makeover import (CartoonRuntime, CartoonError, CartoonCancelled,
    validate_options, prepare_reference, preserve_palette, palette_colors, fidelity_checks, model_status, finish_cartoon,
    sketch_profile, resolve_sketch_mode, development_guide)
from lesson_video.cartoon_web import create_app


def drawing():
    im = Image.new('RGB', (200, 260), 'white'); draw = ImageDraw.Draw(im)
    draw.rounded_rectangle((45, 15, 155, 120), radius=10, fill='#78c8be', outline='#344058', width=5)
    draw.rectangle((65, 135, 135, 200), fill='#a494df', outline='#344058', width=5)
    draw.line((70, 200, 65, 245), fill='#344058', width=5); draw.line((130, 200, 135, 245), fill='#344058', width=5)
    buf = BytesIO(); im.save(buf, format='PNG'); return buf.getvalue()


def sparse_person():
    """Uncolored linework with a closed head and thin torso/limbs."""
    image = Image.new('RGB', (384, 512), 'white'); draw = ImageDraw.Draw(image)
    draw.ellipse((150, 45, 230, 125), outline='#363249', width=4)
    draw.line((190, 125, 190, 300), fill='#363249', width=4)
    draw.line((100, 205, 280, 205), fill='#363249', width=4)
    draw.line((190, 300, 115, 455), fill='#363249', width=4)
    draw.line((190, 300, 265, 455), fill='#363249', width=4)
    return image


def developed_person():
    """Same layout and pose, but with filled shapes around the source lines."""
    image = Image.new('RGB', (384, 512), 'white'); draw = ImageDraw.Draw(image)
    draw.ellipse((150, 45, 230, 125), fill='#8bd4c0', outline='#363249', width=4)
    draw.rounded_rectangle((165, 130, 215, 305), radius=20, fill='#987ed3', outline='#363249', width=3)
    draw.line((102, 205, 278, 205), fill='#8bd4c0', width=20)
    draw.line((183, 297, 115, 450), fill='#987ed3', width=20)
    draw.line((197, 297, 265, 450), fill='#987ed3', width=20)
    return image


class CartoonCoreTests(unittest.TestCase):
    def test_options_are_bounded_and_do_not_accept_hidden_model_settings(self):
        self.assertEqual(validate_options().style, 'soft3d')
        for value in [{'unknown': 3}, {'seed': True}, {'seed': -1}, {'style': []}, {'strength': {}},
                      {'sketch_mode': 'unknown'}, {'sketch_mode': []}, {'sketch_mode': True},
                      {'idea': 'person@example.com'}, {'idea': 'x'*241}, {'idea': 'a nude person'}]:
            with self.subTest(value=value), self.assertRaises(CartoonError): validate_options(value)

    def test_sketch_mode_is_explicit_and_automatic_choice_can_be_overridden(self):
        self.assertEqual(validate_options().sketch_mode, 'auto')
        for mode in ['auto', 'preserve', 'develop']:
            self.assertEqual(validate_options({'sketch_mode': mode}).sketch_mode, mode)
        sparse = sparse_person(); colored, _ = prepare_reference(drawing())
        self.assertTrue(sketch_profile(sparse)['sparse'])
        self.assertFalse(sketch_profile(colored)['sparse'])
        for key in ['ink_density', 'filled_density']:
            self.assertGreaterEqual(sketch_profile(sparse)[key], 0)
            self.assertLessEqual(sketch_profile(sparse)[key], 1)
        self.assertEqual(resolve_sketch_mode(sparse), 'develop')
        self.assertEqual(resolve_sketch_mode(colored), 'preserve')
        self.assertEqual(resolve_sketch_mode(sparse, 'preserve'), 'preserve')
        self.assertEqual(resolve_sketch_mode(colored, 'develop'), 'develop')

    def test_reference_and_edge_guides_are_derived_without_mutating_the_source(self):
        raw = drawing(); old = bytes(raw); reference, edges = prepare_reference(raw)
        self.assertEqual(reference.size, (384, 512)); self.assertEqual(edges.size, reference.size)
        self.assertEqual(raw, old); self.assertTrue(palette_colors(reference))

    def test_sparse_guide_adds_bounded_volume_and_keeps_detailed_guide(self):
        raw = sparse_person(); before = raw.tobytes()
        import cv2
        import numpy as np
        original = Image.fromarray(cv2.Canny(np.asarray(raw), 40, 110)).convert('RGB')
        guide = development_guide(raw, original)
        self.assertEqual(raw.tobytes(), before)
        self.assertEqual(guide.size, raw.size)
        # Two outside contours now enclose the source's thin horizontal arm.
        arm_edges = np.flatnonzero(np.asarray(guide)[190:221, 130, 0]) + 190
        self.assertGreaterEqual(len(arm_edges), 2)
        self.assertLess(arm_edges.min(), 203)
        self.assertGreater(arm_edges.max(), 210)
        colored, edges = prepare_reference(drawing())
        self.assertEqual(development_guide(colored, edges).tobytes(), edges.tobytes())

    def test_palette_alignment_uses_source_colors_and_keeps_white(self):
        reference, _ = prepare_reference(drawing())
        candidate = reference.copy(); aligned = preserve_palette(candidate, reference)
        self.assertEqual(aligned.getpixel((0, 0)), (255, 255, 255)); self.assertEqual(aligned.size, reference.size)
        self.assertLessEqual(len(palette_colors(aligned)), 6)

    def test_default_dark_pen_is_not_treated_as_a_filled_character_color(self):
        source, candidate = sparse_person(), developed_person()
        self.assertEqual(palette_colors(source), [])
        buffer = BytesIO(); source.save(buffer, format='PNG')
        normalized, _ = prepare_reference(buffer.getvalue())
        self.assertEqual(palette_colors(normalized), [], 'Antialiased default pen must stay neutral too')
        self.assertEqual(preserve_palette(candidate, source).tobytes(), candidate.tobytes())
        colored, _ = prepare_reference(drawing())
        self.assertTrue(palette_colors(colored), 'Bright filled colors must still guide palette alignment')

    def test_fidelity_checks_reject_empty_output_and_border_filling(self):
        reference, _ = prepare_reference(drawing())
        self.assertTrue(fidelity_checks(reference, reference)['passed'])
        self.assertFalse(fidelity_checks(reference, Image.new('RGB', reference.size, 'white'))['passed'])
        self.assertFalse(fidelity_checks(reference, Image.new('RGB', reference.size, 'black'))['passed'])

    def test_develop_mode_accepts_added_body_volume_without_weakening_preserve_mode(self):
        source, candidate = sparse_person(), developed_person()
        self.assertFalse(fidelity_checks(source, candidate, sketch_mode='preserve')['passed'])
        self.assertTrue(fidelity_checks(source, candidate, sketch_mode='develop')['passed'])

    def test_develop_mode_rejects_empty_clipped_shifted_and_unrelated_foreground(self):
        source, candidate = sparse_person(), developed_person()
        shifted = Image.new('RGB', source.size, 'white'); shifted.paste(candidate, (110, 0))
        clipped = candidate.copy(); ImageDraw.Draw(clipped).rectangle((0, 220, 383, 511), fill='white')
        huge = Image.new('RGB', source.size, 'white')
        ImageDraw.Draw(huge).rectangle((80, 35, 300, 470), fill='#78c8be')
        blobs = Image.new('RGB', source.size, 'white'); draw = ImageDraw.Draw(blobs)
        for box in [(45, 40, 105, 100), (280, 60, 340, 120), (40, 370, 100, 450), (290, 370, 350, 450)]:
            draw.ellipse(box, fill='#a494df')
        cases = {'blank': Image.new('RGB', source.size, 'white'),
                 'border_filling': Image.new('RGB', source.size, 'black'),
                 'clipped_character': clipped, 'shifted_character': shifted,
                 'filled_rectangle': huge, 'unrelated_blobs': blobs}
        for name, image in cases.items():
            with self.subTest(name=name):
                self.assertFalse(fidelity_checks(source, image, sketch_mode='develop')['passed'])

    def test_develop_mode_does_not_label_a_near_identical_raster_as_a_redraw(self):
        source = sparse_person(); near_identical = source.copy()
        near_identical.putpixel((190, 250), (70, 65, 88))
        for image in [source, near_identical]:
            with self.subTest(image=image):
                self.assertFalse(fidelity_checks(source, image, sketch_mode='develop')['passed'])
        recolored = source.copy()
        recolored.paste('#68bcd0', (0, 0, *source.size), source.convert('L').point(lambda x: 255 if x < 220 else 0))
        self.assertFalse(fidelity_checks(source, recolored, sketch_mode='develop')['passed'])

    def test_missing_cache_does_not_trigger_a_download(self):
        with patch('lesson_video.cartoon_makeover.DEFAULT_CACHE', Path('/tmp/no-cartoon-model')):
            self.assertFalse(model_status(Path('/tmp/no-cartoon-model'))['ready'])

    def test_cartoon_cutout_keeps_enclosed_white_details_and_a_transparent_border(self):
        im=Image.new('RGB',(100,140),'white');draw=ImageDraw.Draw(im)
        draw.rectangle((25,20,75,120),fill='white',outline='#334455',width=4)
        out=finish_cartoon(im)
        self.assertEqual(out.size,(600,800));self.assertEqual(out.getpixel((0,0))[3],0)
        self.assertGreater(out.getpixel((300,400))[3],240)

    def test_cartoon_cutout_removes_grey_paper_without_erasing_enclosed_white(self):
        # These backgrounds are intentionally lighter than the fidelity ink
        # threshold but darker than the previous cutout threshold of 247.
        for paper in [(235,235,235), (226,232,239)]:
            with self.subTest(paper=paper):
                im=Image.new('RGB',(120,160),paper);draw=ImageDraw.Draw(im)
                draw.rectangle((40,30,80,130),fill='white',outline='#334455',width=4)
                out=finish_cartoon(im)
                self.assertEqual(out.getpixel((60,400))[3],0,
                                 'Pale paper must not remain as an opaque rectangular patch')
                self.assertEqual(out.getpixel((300,400)),(255,255,255,255),
                                 'White inside a closed character outline must stay opaque')
                alpha=out.getchannel('A');bounds=alpha.point(lambda a: 255 if a>24 else 0).getbbox()
                self.assertLess(bounds[2]-bounds[0],360)

    def test_cartoon_cutout_removes_paper_from_all_edges_and_rejects_empty_paper(self):
        im=Image.new('RGB',(120,160),(235,235,235));draw=ImageDraw.Draw(im)
        draw.rectangle((0,0,5,5),fill='#334455')
        draw.rectangle((40,30,80,130),fill='#8bd4c0',outline='#334455',width=4)
        out=finish_cartoon(im)
        self.assertEqual(out.getpixel((540,400))[3],0,
                         'Ink in the upper-left corner must not block removing the paper')
        with self.assertRaisesRegex(ValueError,'Draw a character first'):
            finish_cartoon(Image.new('RGB',(120,160),(235,235,235)))

    @unittest.skipUnless(importlib.util.find_spec('torch'), 'Install requirements-cartoon.lock.txt for mocked diffusion runtime checks.')
    def test_safety_rejection_and_cancellation_never_return_an_image(self):
        runtime = CartoonRuntime(); image, _ = prepare_reference(drawing())
        class Tokenizer:
            def __call__(self, *args, **kwargs): return SimpleNamespace(input_ids=[])
            def decode(self, ids): return 'a friendly robot'
        class Pipe:
            tokenizer = Tokenizer()
            def __call__(self, **kwargs): return SimpleNamespace(images=[image], nsfw_content_detected=[True])
        runtime.pipe = Pipe(); runtime.device = 'cpu'
        with self.assertRaisesRegex(CartoonError, 'safety check'): runtime.generate(drawing())
        with self.assertRaises(CartoonCancelled): runtime.generate(drawing(), cancelled=lambda: True)
        self.assertFalse(runtime.lock.locked())

    @unittest.skipUnless(importlib.util.find_spec('torch'), 'Install requirements-cartoon.lock.txt for mocked diffusion runtime checks.')
    def test_missing_safety_results_fail_closed_and_release_the_worker(self):
        image, _ = prepare_reference(drawing())
        class Tokenizer:
            def __call__(self, *args, **kwargs): return SimpleNamespace(input_ids=[])
            def decode(self, ids): return 'a friendly robot'
        class Pipe:
            tokenizer = Tokenizer()
            def __init__(self, result): self.result = result
            def __call__(self, **kwargs): return self.result
        for result in [SimpleNamespace(images=[image]),
                       SimpleNamespace(images=[image], nsfw_content_detected=None),
                       SimpleNamespace(images=[image], nsfw_content_detected=[])]:
            with self.subTest(result=result):
                runtime = CartoonRuntime(); runtime.pipe = Pipe(result); runtime.device = 'cpu'
                with self.assertRaisesRegex(CartoonError, 'safety check'):
                    runtime.generate(drawing())
                self.assertFalse(runtime.lock.locked())


class FakeRuntime:
    def __init__(self, block=False): self.started = threading.Event(); self.release = threading.Event(); self.block = block
    def generate(self, raw, options, *, progress, cancelled):
        self.started.set(); progress('generating', 50)
        if self.block: self.release.wait(3)
        if cancelled(): raise CartoonCancelled('Cancelled')
        image, _ = prepare_reference(raw)
        return image, {'safety_checker_passed': True, 'checks': {'passed': True}}


class CartoonWebTests(unittest.TestCase):
    def setUp(self):
        self.runtime = FakeRuntime(); self.app = create_app(self.runtime); self.client = self.app.test_client()
        self.headers = {'X-Lesson-Buddy-Local': '1'}
        self.payload = {'image': 'data:image/png;base64,'+base64.b64encode(drawing()).decode(), 'options': {}}
    def submit(self):
        response = self.client.post('/api/cartoon/jobs', json=self.payload, headers=self.headers)
        self.assertEqual(response.status_code, 202); return response.get_json()
    def ready(self, job):
        headers = {'Authorization': 'Bearer '+job['token']}
        for _ in range(100):
            r = self.client.get('/api/cartoon/jobs/'+job['id'], headers=headers).get_json()
            if r['state'] not in ('queued', 'running'): return r, headers
            time.sleep(.01)
        self.fail('Fake job did not finish')

    def test_local_host_origin_and_custom_header_boundaries(self):
        self.assertEqual(self.client.get('/api/cartoon/status', headers={'Host':'evil.example'}).status_code, 403)
        self.assertEqual(self.client.post('/api/cartoon/jobs', json=self.payload).status_code, 403)
        self.assertEqual(self.client.post('/api/cartoon/jobs', json=self.payload, headers={**self.headers,'Origin':'https://evil.example'}).status_code, 403)
        response = self.client.get('/api/cartoon/status'); self.assertNotIn('Access-Control-Allow-Origin', response.headers)

    def test_job_tokens_protect_status_and_result_and_source_hash_is_retained(self):
        job = self.submit(); result, headers = self.ready(job)
        self.assertEqual(result['state'], 'ready'); self.assertEqual(result['source_sha256'], job['source_sha256'])
        self.assertEqual(self.client.get('/api/cartoon/jobs/'+job['id']).status_code, 404)
        image = self.client.get('/api/cartoon/jobs/'+job['id']+'/image', headers=headers)
        self.assertEqual(image.status_code, 200); self.assertEqual(image.mimetype, 'image/png')
        self.assertEqual(Image.open(BytesIO(image.data)).size, (600, 800)); self.assertNotIn('token', result)

    def test_one_job_and_cancellation_preserve_no_late_result(self):
        self.runtime.block = True; job = self.submit(); self.runtime.started.wait(1)
        self.assertEqual(self.client.post('/api/cartoon/jobs', json=self.payload, headers=self.headers).status_code, 409)
        headers = {**self.headers, 'Authorization':'Bearer '+job['token']}
        self.assertEqual(self.client.delete('/api/cartoon/jobs/'+job['id'], headers=headers).status_code, 200)
        self.runtime.release.set(); result, _ = self.ready(job)
        self.assertEqual(result['state'], 'cancelled')
        self.assertEqual(self.client.get('/api/cartoon/jobs/'+job['id']+'/image', headers=headers).status_code, 404)

    def test_remote_or_executable_sources_and_extra_options_are_rejected(self):
        for image in ['https://example.com/drawing.png', 'data:image/svg+xml;base64,abc', 'data:image/png;base64,!!!']:
            with self.subTest(image=image):
                r=self.client.post('/api/cartoon/jobs',json={**self.payload,'image':image},headers=self.headers)
                self.assertEqual(r.status_code,400)
        self.assertEqual(self.client.post('/api/cartoon/jobs',json={**self.payload,'options':{'model':'evil'}},headers=self.headers).status_code,400)


if __name__ == '__main__': unittest.main()
