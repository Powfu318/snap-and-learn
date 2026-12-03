"""Optional local, reference-guided cartoon redraw. No hosted inference calls."""
from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
import importlib.util
import re
import threading
import time

from PIL import Image, ImageFilter, ImageOps
from character_studio.images import normalize_image, png_bytes

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CACHE = ROOT / '.cache/cartoon_models'
BASE = ('Lykon/dreamshaper-8', 'a7e52b98680b1ba8ff7bce97c7f9f2e2e5337917')
CONTROL = ('lllyasviel/control_v11p_sd15_canny', '115a470d547982438f70198e353a921996e2e819')
DOWNLOAD_BYTES = 3_463_219_720
STYLES = {
    'soft3d': 'polished cute 3D cartoon toy, rounded clay forms, soft ambient shading',
    'storybook': 'polished friendly 2D storybook cartoon sticker, smooth confident outlines, softly rounded shapes, simple soft cel shading',
    'comic': 'polished friendly 2D comic cartoon sticker, bold smooth ink outlines, clean flat colors, simple cel shading',
}
STRENGTHS = {'gentle': .65, 'balanced': .80, 'creative': .85}
CONTROL_SCALES = {'gentle': .75, 'balanced': .40, 'creative': .30}
DEVELOP_STRENGTHS = {'gentle': .82, 'balanced': .90, 'creative': .94}
DEVELOP_CONTROL_SCALES = {'gentle': .65, 'balanced': .50, 'creative': .34}
DEVELOP_CONTROL_END = {'gentle': .90, 'balanced': .80, 'creative': .65}
NEGATIVE = ('photo, photorealistic, scary, violence, weapon, blood, nude, sexual, text, '
            'logo, watermark, background scene, extra characters, extra limbs, cropped, '
            'missing limbs, blurry, messy scribbles, rough broken contours, unwanted ruffles, realistic person')


class CartoonError(ValueError):
    pass


class CartoonCancelled(CartoonError):
    pass


@dataclass(frozen=True)
class CartoonOptions:
    idea: str = ''
    style: str = 'soft3d'
    strength: str = 'balanced'
    seed: int = 24
    sketch_mode: str = 'auto'


def validate_options(value=None):
    value = {} if value is None else value
    if not isinstance(value, dict) or set(value) - {'idea', 'style', 'strength', 'seed', 'sketch_mode'}:
        raise CartoonError('Choose the displayed cartoon options.')
    idea = value.get('idea', '')
    if not isinstance(idea, str) or len(idea) > 240 or re.search(r'[\x00-\x1f\x7f]', idea):
        raise CartoonError('Describe your character in at most 240 characters.')
    if re.search(r'https?:|www\.|[\w.+-]+@[\w.-]+\.[a-z]{2,}|(?:\d[\s()+.-]*){7}', idea, re.I):
        raise CartoonError('Describe the character without links or personal contact details.')
    if re.search(r'\b(?:porn\w*|nude|naked|sex(?:ual)?|rape|suicide|kill|murder|blood|gore|gun|rifle|bomb)\b', idea, re.I):
        raise CartoonError('Describe a friendly character with colors and accessories.')
    style, strength, seed = value.get('style', 'soft3d'), value.get('strength', 'balanced'), value.get('seed', 24)
    sketch_mode = value.get('sketch_mode', 'auto')
    if not isinstance(style, str) or not isinstance(strength, str) or style not in STYLES or strength not in STRENGTHS or type(seed) is not int or not 0 <= seed < 2**31:
        raise CartoonError('Choose a supported style, change level, and seed.')
    if not isinstance(sketch_mode, str) or sketch_mode not in ('auto', 'preserve', 'develop'):
        raise CartoonError('Choose how AI should use your sketch.')
    return CartoonOptions(idea.strip(), style, strength, seed, sketch_mode)


def snapshot_path(cache, model):
    return Path(cache) / ('models--' + model[0].replace('/', '--')) / 'snapshots' / model[1]


def model_status(cache=DEFAULT_CACHE):
    base, control = snapshot_path(cache, BASE), snapshot_path(cache, CONTROL)
    required = [base / p for p in ('model_index.json', 'unet/diffusion_pytorch_model.fp16.safetensors',
                'vae/diffusion_pytorch_model.fp16.safetensors', 'text_encoder/model.fp16.safetensors',
                'safety_checker/model.fp16.safetensors', 'feature_extractor/preprocessor_config.json')]
    required.append(control / 'diffusion_pytorch_model.fp16.safetensors')
    dependencies = all(importlib.util.find_spec(name) for name in ('torch', 'diffusers', 'cv2'))
    return {'ready': bool(dependencies and all(p.is_file() for p in required)), 'download_bytes': DOWNLOAD_BYTES,
            'local_only': True, 'safety_checker': True, 'message': 'Local cartoon model ready.' if dependencies and all(p.is_file() for p in required)
            else 'Run the local cartoon setup to install the runtime and download about 3.5 GB of model files.'}


def download_models(cache=DEFAULT_CACHE):
    from huggingface_hub import snapshot_download
    for name, revision in (BASE, CONTROL):
        snapshot_download(name, revision=revision, cache_dir=cache,
                          allow_patterns=['*.json', 'tokenizer/*.txt', '*.fp16.safetensors'], max_workers=4)


def prepare_reference(raw):
    """Keep source colors as img2img conditioning and produce a separate edge guide."""
    import cv2
    import numpy as np
    drawing = normalize_image(raw)
    white = Image.new('RGBA', drawing.size, 'white'); white.alpha_composite(drawing)
    reference = white.convert('RGB').resize((384, 512), Image.Resampling.LANCZOS)
    blurred = np.asarray(reference.filter(ImageFilter.GaussianBlur(2.5)))
    edges = Image.fromarray(cv2.Canny(blurred, 40, 110)).convert('RGB')
    return reference, edges


def palette_colors(reference):
    import cv2
    import numpy as np
    rgb = np.asarray(reference)
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    # Near-black pen strokes are structure, not an instruction to tint every fill.
    # In particular, the studio's dark-purple default pen must stay neutral here.
    selected = rgb[(hsv[:, :, 1] > 60) & (hsv[:, :, 2] > 110)]
    if not len(selected):
        return []
    # Quantize only the child's visible colors; white paper and dark outlines do not dominate.
    sample = Image.fromarray(selected[::max(1, len(selected)//20000)][None, :, :])
    quantized = sample.quantize(colors=6)
    palette = quantized.getpalette()
    counts = sorted(quantized.getcolors(), reverse=True)
    colors = [palette[3*i:3*i+3] for count, i in counts if count >= len(sample.getdata())*.025]
    return colors[:6]


def preserve_palette(candidate, reference):
    """Align generated chroma to the source palette, retaining generated light/shade."""
    import cv2
    import numpy as np
    palette = palette_colors(reference)
    if not palette:
        return candidate.convert('RGB')
    rgb = np.asarray(candidate.convert('RGB'))
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV).astype(np.float32)
    anchors = cv2.cvtColor(np.asarray([palette], dtype=np.uint8), cv2.COLOR_RGB2HSV)[0].astype(np.float32)
    diff = np.abs(hsv[:, :, None, 0] - anchors[None, None, :, 0]); distance = np.minimum(diff, 180-diff)
    nearest = anchors[np.argmin(distance, axis=2)]
    colored = (hsv[:, :, 1] > 30) & (hsv[:, :, 2] > 35)
    hsv[:, :, 0][colored] = nearest[:, :, 0][colored]
    hsv[:, :, 1][colored] = .80*nearest[:, :, 1][colored] + .20*hsv[:, :, 1][colored]
    return Image.fromarray(cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2RGB))


def sketch_profile(reference):
    """Geometric routing hints, not a semantic prediction of what a child drew."""
    import cv2
    import numpy as np
    rgb = np.asarray(reference.convert('RGB'))
    ink = (rgb.min(axis=2) < 220).astype(np.uint8)
    points = cv2.findNonZero(ink)
    if points is None:
        return {'ink_density': 0., 'filled_density': 0., 'sparse': False, 'line_art': False}
    _, _, width, height = cv2.boundingRect(points)
    area = max(1, width*height)
    closed = cv2.morphologyEx(ink, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    filled = np.zeros_like(ink)
    cv2.drawContours(filled, contours, -1, 1, cv2.FILLED)
    density, filled_density = float(ink.sum()/area), float(filled.sum()/area)
    return {'ink_density': round(density, 4), 'filled_density': round(filled_density, 4),
            'sparse': bool(density < .16 and filled_density < .40),
            'line_art': bool(density < .35 and not palette_colors(reference))}


def resolve_sketch_mode(reference, requested='auto'):
    if requested not in ('auto', 'preserve', 'develop'):
        raise CartoonError('Choose how AI should use your sketch.')
    if requested != 'auto':
        return requested
    profile = sketch_profile(reference)
    return 'develop' if profile['sparse'] or profile['line_art'] else 'preserve'


def development_guide(reference, original_edges):
    """Give sparse lines bounded volume without inventing semantic body parts."""
    if not sketch_profile(reference)['sparse']:
        return original_edges
    import cv2
    import numpy as np
    ink = (np.asarray(reference.convert('RGB')).min(axis=2) < 220).astype(np.uint8)
    closed = cv2.morphologyEx(ink, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    filled = np.zeros_like(ink)
    cv2.drawContours(filled, contours, -1, 255, cv2.FILLED)
    filled = cv2.dilate(filled, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
    return Image.fromarray(cv2.Canny(filled, 40, 110)).convert('RGB')


def generation_settings(options, sketch_mode):
    if sketch_mode == 'develop':
        return {'strength': DEVELOP_STRENGTHS[options.strength],
                'controlnet_conditioning_scale': DEVELOP_CONTROL_SCALES[options.strength],
                'control_guidance_end': DEVELOP_CONTROL_END[options.strength]}
    return {'strength': STRENGTHS[options.strength],
            'controlnet_conditioning_scale': CONTROL_SCALES[options.strength],
            'control_guidance_end': 1.0}


def fidelity_checks(reference, candidate, *, sketch_mode='preserve'):
    """Image checks catch large drift, without claiming semantic identity verification."""
    import cv2
    import numpy as np
    def mask(image):
        a = np.asarray(image.convert('RGB')); return (a.min(axis=2) < 220).astype(np.uint8)
    if sketch_mode not in ('preserve', 'develop'):
        raise CartoonError('Choose how AI should use your sketch.')
    candidate = candidate.convert('RGB').resize(reference.size)
    a, b = mask(reference), mask(candidate)
    # A small tolerance allows a cleaner contour without demanding identical strokes.
    kernel = np.ones((11, 11), dtype=np.uint8)
    a_near, b_near = cv2.dilate(a, kernel), cv2.dilate(b, kernel)
    recall = float((a*b_near).sum()/max(1, a.sum())); precision = float((b*a_near).sum()/max(1, b.sum()))
    border = int(b[:4].sum()+b[-4:].sum()+b[:, :4].sum()+b[:, -4:].sum())
    checks = {'source_coverage': round(recall, 3), 'candidate_alignment': round(precision, 3),
              'border_ink_pixels': border, 'sketch_mode': sketch_mode}
    if sketch_mode == 'preserve':
        return {**checks, 'passed': bool(recall >= .60 and precision >= .55 and border < 50)}

    # A line can stand for an arm, not the final arm's entire painted area.
    # Fill closed outlines and permit bounded thickness around open strokes.
    closed = cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    envelope = np.zeros_like(a)
    cv2.drawContours(envelope, contours, -1, 1, cv2.FILLED)
    radius = max(11, int(min(reference.size)*.105) | 1)
    envelope = cv2.dilate(envelope, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (radius, radius)))
    envelope_alignment = float((b*envelope).sum()/max(1, b.sum()))
    ap, bp = cv2.findNonZero(a), cv2.findNonZero(b)
    if ap is None or bp is None:
        return {**checks, 'envelope_alignment': 0., 'visible_change': 0., 'passed': False}
    ax, ay, aw, ah = cv2.boundingRect(ap)
    bx, by, bw, bh = cv2.boundingRect(bp)
    overlap = max(0, min(ax+aw, bx+bw)-max(ax, bx))*max(0, min(ay+ah, by+bh)-max(ay, by))
    bbox_iou = float(overlap/max(1, aw*ah+bw*bh-overlap))
    size_ratio = float(bw*bh/max(1, aw*ah))
    centroid_shift = float(max(abs((ax+aw/2)-(bx+bw/2))/reference.width,
                               abs((ay+ah/2)-(by+bh/2))/reference.height))
    occupancy = float(b.sum()/max(1, bw*bh))
    ink_ratio = float(b.sum()/max(1, a.sum()))
    count, _, stats, _ = cv2.connectedComponentsWithStats(
        cv2.morphologyEx(b, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)), connectivity=8)
    largest_component = float(stats[1:, cv2.CC_STAT_AREA].max()/max(1, stats[1:, cv2.CC_STAT_AREA].sum())) if count > 1 else 0.
    union = (a | b).astype(bool)
    difference = np.abs(np.asarray(reference.convert('RGB'), dtype=np.float32)-np.asarray(candidate, dtype=np.float32))
    visible_change = float(difference[union].mean()/255) if union.any() else 0.
    shape_change = float((a ^ b).sum()/max(1, union.sum()))
    profile = sketch_profile(reference)
    needs_fuller_forms = profile['sparse'] or profile['line_art']
    max_ink_ratio = 20 if profile['sparse'] else 8
    checks.update(envelope_alignment=round(envelope_alignment, 3), bbox_iou=round(bbox_iou, 3),
                  size_ratio=round(size_ratio, 3), centroid_shift=round(centroid_shift, 3),
                  foreground_occupancy=round(occupancy, 3), ink_ratio=round(ink_ratio, 3),
                  largest_component=round(largest_component, 3), visible_change=round(visible_change, 3),
                  shape_change=round(shape_change, 3))
    checks['passed'] = bool(recall >= .60 and envelope_alignment >= .65 and bbox_iou >= .42
                            and .45 <= size_ratio <= 1.65 and centroid_shift <= .12
                            and .035 <= occupancy <= .92 and .40 <= ink_ratio <= max_ink_ratio
                            and largest_component >= .40 and visible_change >= .045
                            and (not needs_fuller_forms or shape_change >= .08) and border < 50)
    return checks


def finish_cartoon(image):
    """Remove edge-connected pale paper, keeping enclosed white toy details."""
    import cv2
    import numpy as np
    rgb = np.asarray(image.convert('RGB'))
    # Use the same visible-ink boundary as the drawing checks. Diffusion often
    # returns pale grey paper rather than RGB255, which must not become a card.
    ink = (rgb.min(axis=2) < 220).astype(np.uint8)*255
    ink = cv2.morphologyEx(ink, cv2.MORPH_CLOSE,
                           cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    # Seed every edge, not just (0, 0): a stray corner mark must not prevent
    # removing the rest of the paper. Closed outlines protect white interiors.
    _, labels = cv2.connectedComponents((ink == 0).astype(np.uint8), connectivity=4)
    edge_labels = np.unique(np.concatenate((labels[0], labels[-1], labels[:, 0], labels[:, -1])))
    outside = np.isin(labels, edge_labels[edge_labels != 0])
    mask = (~outside).astype(np.uint8)*255
    result = image.convert('RGBA'); result.putalpha(Image.fromarray(mask).filter(ImageFilter.GaussianBlur(.35)))
    return normalize_image(png_bytes(result), remove_paper=False)


class CartoonRuntime:
    def __init__(self, cache=DEFAULT_CACHE):
        self.cache = Path(cache); self.pipe = None; self.device = None; self.lock = threading.Lock()

    def _load(self, progress, cancelled):
        if self.pipe is not None:
            return
        if not model_status(self.cache)['ready']:
            raise CartoonError(model_status(self.cache)['message'])
        import torch
        from diffusers import ControlNetModel, StableDiffusionControlNetImg2ImgPipeline, DPMSolverMultistepScheduler
        self.device = 'mps' if torch.backends.mps.is_available() else 'cuda' if torch.cuda.is_available() else 'cpu'
        # Full precision prevents half-precision NaNs observed on the tested M4/MPS path.
        dtype = torch.float32
        progress('loading', 0)
        control = ControlNetModel.from_pretrained(snapshot_path(self.cache, CONTROL), torch_dtype=dtype,
                    variant='fp16', use_safetensors=True, local_files_only=True)
        pipe = StableDiffusionControlNetImg2ImgPipeline.from_pretrained(snapshot_path(self.cache, BASE),
                    controlnet=control, torch_dtype=dtype, variant='fp16', use_safetensors=True, local_files_only=True)
        if pipe.safety_checker is None:
            raise CartoonError('The local safety checker is missing. Re-run setup before generating.')
        pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config,
                    use_karras_sigmas=True, algorithm_type='dpmsolver++')
        pipe.to(self.device); pipe.enable_attention_slicing(); pipe.enable_vae_slicing()
        # Keep filtering enabled, using CPU float32 CLIP to avoid device-specific
        # numerical differences in this separate safety decision.
        checker = pipe.safety_checker.to('cpu', dtype=torch.float32)
        def check(images, clip_input):
            return checker(images=images, clip_input=clip_input.to('cpu', dtype=torch.float32))
        pipe.safety_checker = check
        if cancelled():
            raise CartoonCancelled('Cartoon makeover cancelled. Your original is safe.')
        self.pipe = pipe

    def generate(self, raw, options=None, *, progress=lambda stage, value: None, cancelled=lambda: False):
        options = validate_options(options)
        reference, edges = prepare_reference(raw)
        sketch_mode = resolve_sketch_mode(reference, options.sketch_mode)
        if sketch_mode == 'develop':
            edges = development_guide(reference, edges)
        settings = generation_settings(options, sketch_mode)
        if not self.lock.acquire(blocking=False):
            raise CartoonError('One cartoon makeover is already running. Wait or cancel it first.')
        started = time.monotonic()
        try:
            self._load(progress, cancelled)
            import torch
            if cancelled():
                raise CartoonCancelled('Cartoon makeover cancelled. Your original is safe.')
            def step(pipe, step, timestep, callback_kwargs):
                if cancelled() or time.monotonic()-started > 8*60:
                    raise CartoonCancelled('Cartoon makeover cancelled or timed out. Your original is safe.')
                progress('generating', min(95, 100*(step+1)/max(1, int(30*settings['strength']))))
                return callback_kwargs
            # Put framing before the optional hint; bound the hint to CLIP's budget.
            hint = self.pipe.tokenizer.decode(self.pipe.tokenizer(options.idea, add_special_tokens=False,
                    max_length=24, truncation=True).input_ids) if options.idea else 'the same imaginary character'
            if sketch_mode == 'develop':
                framing = ('small full-body figure, centered with wide white margins'
                           if sketch_profile(reference)['sparse'] else 'full body, white background')
                prompt = (f'{framing}, {STYLES[options.style]}, {hint}, rounded body and limbs, '
                          'keep sketch pose and head')
            else:
                prompt = (f'{STYLES[options.style]}, {hint}, full body, centered on pure white background, '
                          'same source silhouette, pose and colors')
            result = self.pipe(prompt=prompt, negative_prompt=NEGATIVE, image=reference, control_image=edges,
                      **settings, num_inference_steps=30, guidance_scale=7,
                      generator=torch.Generator(device='cpu').manual_seed(options.seed),
                      callback_on_step_end=step)
            if cancelled():
                raise CartoonCancelled('Cartoon makeover cancelled. Your original is safe.')
            safety_flags = getattr(result, 'nsfw_content_detected', None)
            if (not isinstance(safety_flags, (list, tuple)) or len(safety_flags) != len(result.images)
                    or not safety_flags or not all(flag is False for flag in safety_flags)):
                raise CartoonError('The image safety check did not approve this version. Your original is safe.')
            progress('checking', 97)
            candidate = preserve_palette(result.images[0], reference)
            checks = fidelity_checks(reference, candidate, sketch_mode=sketch_mode)
            if not checks['passed']:
                if sketch_mode == 'develop' and checks.get('visible_change', 1) < .045:
                    raise CartoonError('This proposal stayed too close to the sketch. Try Balanced or More creative and describe the character. Your original is safe.')
                raise CartoonError('This version changed the drawing too much. Try Gentle and describe the features to keep. Your original is safe.')
            return candidate, {'checks': checks, 'seed': options.seed, 'device': self.device,
                    'seconds': round(time.monotonic()-started, 2), 'palette': palette_colors(reference),
                    'sketch_mode': sketch_mode, 'requested_sketch_mode': options.sketch_mode,
                    'sketch_profile': sketch_profile(reference), 'generation_settings': settings,
                    'models': [list(BASE), list(CONTROL)], 'safety_checker_passed': True}
        finally:
            self.lock.release()
