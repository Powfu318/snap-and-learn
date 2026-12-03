import hashlib
import io
import shutil
import tempfile
import zipfile
from pathlib import Path
from PIL import Image

ASSETS = Path(__file__).resolve().parents[1] / 'assets' / 'math_video'
THEMES = {'dino_space': {'label': 'Dinosaur · Space', 'en': 'energy units', 'color': '#2864bd', 'mission_en': 'Collect energy for our spaceship!', 'end_en': 'Energy collected. Ready for launch!'}, 'rabbit_forest': {'label': 'Rabbit · Forest', 'en': 'crystals', 'color': '#27845c', 'mission_en': 'Collect crystals to light the forest!', 'end_en': 'Crystals collected. The forest glows!'}, 'dog_stadium': {'label': 'Puppy · Stadium', 'en': 'training balls', 'color': '#2274b5', 'mission_en': 'Count the balls before our game!', 'end_en': 'Balls counted. Let the game begin!'}, 'fox_ocean': {'label': 'Fox · Ocean', 'en': 'pearls', 'color': '#087f9c', 'mission_en': 'Count pearls on our ocean quest!', 'end_en': 'Pearls counted. Quest complete!'}}
VOICES = {'Jenny · English friendly': ('en-US-JennyNeural', 'en'), 'Aria · English warm': ('en-US-AriaNeural', 'en'), 'Ana · English youthful': ('en-US-AnaNeural', 'en'), 'Guy · English adventure': ('en-US-GuyNeural', 'en')}
POSES = ('idle', 'thinking', 'pointing', 'celebrating')
def import_assets(uploaded):
    """Accept the complete ZIP or all four small ZIPs. Copy only known image assets."""
    with tempfile.TemporaryDirectory(prefix='math-assets-') as folder:
        return _import_assets(uploaded, Path(folder))

def _import_assets(uploaded, staging):
    count = 0
    for filename, payload in uploaded.items():
        if not filename.lower().endswith('.zip'):
            continue
        with zipfile.ZipFile(io.BytesIO(payload)) as archive:
            for entry in archive.infolist():
                parts = Path(entry.filename.replace('\\', '/')).parts
                if '..' in parts or entry.filename.startswith('/'):
                    raise ValueError('Unsafe ZIP path.')
                if entry.is_dir() or len(parts) < 2:
                    continue
                theme, name = parts[-2:]
                if theme not in THEMES or name not in ('background.png', *(p + '.png' for p in POSES)):
                    continue
                if entry.file_size > 50_000_000:
                    raise ValueError('An image asset exceeds the size limit.')
                data = archive.read(entry)
                with Image.open(io.BytesIO(data)) as im:
                    im.verify()
                target = staging / theme / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
                count += 1
    if not count:
        raise ValueError('No assets found. Upload the complete asset ZIP or all four theme ZIPs.')
    validate_assets(asset_root=staging, strict=True)
    for source in staging.glob('*/*.png'):
        target = ASSETS / source.parent.name / source.name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    return validate_assets(strict=True)


def validate_assets(*, strict=False, asset_root=None):
    asset_root = ASSETS if asset_root is None else Path(asset_root)
    missing, warnings = [], []
    for theme in THEMES:
        for name in ('background', *POSES):
            p = asset_root / theme / (name + '.png')
            if not p.is_file():
                missing.append(f'{theme}/{name}.png')
            else:
                load_image(p)
        idle = asset_root / theme / 'idle.png'
        if idle.exists():
            digest = hashlib.sha256(idle.read_bytes()).digest()
            for pose in POSES[1:]:
                p = asset_root / theme / (pose + '.png')
                if p.exists() and hashlib.sha256(p.read_bytes()).digest() == digest:
                    warnings.append(f'{THEMES[theme]["label"]}: {pose} is identical to idle (placeholder asset).')
    if missing:
        if strict:
            raise ValueError('Please upload the missing theme assets:\n' + '\n'.join(missing))
        warnings.append(f'Using built-in drawn theme artwork for {len(missing)} missing optional images.')
    return warnings


def load_image(path):
    """Load a bounded optional PNG; reject invalid supplied files explicitly."""
    path = Path(path)
    if path.stat().st_size > 50_000_000:
        raise ValueError(f'An image asset exceeds the size limit: {path.name}')
    with Image.open(path) as im:
        if im.format != 'PNG' or im.width * im.height > 40_000_000:
            raise ValueError(f'Expected a PNG no larger than 40 million pixels: {path.name}')
        im.load()
        return im.convert('RGBA')
