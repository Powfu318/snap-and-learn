"""Deterministic Pillow artwork for lessons without an external image pack.

These simple vector-style mascots are drawn locally, not recovered source art.
The duplicate in the other lesson package keeps both modules self-contained.
"""
from PIL import Image, ImageDraw

THEMES = ('dino_space', 'rabbit_forest', 'dog_stadium', 'fox_ocean')
POSES = ('idle', 'thinking', 'pointing', 'celebrating')


def draw_background(theme, width=960, height=540):
    """A quiet full-frame gradient with theme details outside the lesson panel."""
    if theme not in THEMES:
        raise ValueError(f'Unknown theme: {theme}')
    if width < 1 or height < 1:
        raise ValueError('Image dimensions must be positive.')
    colors = {
        'dino_space': ((225, 237, 255), (184, 207, 237)),
        'rabbit_forest': ((230, 246, 230), (182, 217, 195)),
        'dog_stadium': ((221, 242, 253), (178, 214, 210)),
        'fox_ocean': ((222, 245, 249), (164, 213, 225)),
    }
    top, bottom = colors[theme]
    strip = Image.new('RGB', (1, height))
    strip.putdata([tuple(round(a+(b-a)*y/max(1, height-1)) for a, b in zip(top, bottom))
                   for y in range(height)])
    im = strip.resize((width, height)).convert('RGBA')
    details = Image.new('RGBA', (960, 540))
    d = ImageDraw.Draw(details)
    if theme == 'dino_space':
        for x, y, r in [(35, 45, 3), (110, 70, 4), (270, 35, 3), (295, 138, 2), (54, 190, 2)]:
            d.ellipse((x-r, y-r, x+r, y+r), fill='#ffffff')
        d.ellipse((130, 22, 218, 110), fill='#c5d8f4')
        d.arc((109, 47, 236, 86), 0, 350, fill='#a2bedf', width=4)
    elif theme == 'rabbit_forest':
        for x, y, r in [(8, 198, 96), (260, 224, 67), (56, 317, 65)]:
            d.rounded_rectangle((x-9, y, x+9, 458), radius=6, fill='#a0c0a6')
            d.ellipse((x-r, y-r, x+r, y+r), fill='#b3d5b8')
        d.ellipse((-120, 410, 550, 670), fill='#94bfa1')
    elif theme == 'dog_stadium':
        d.rounded_rectangle((22, 70, 294, 167), radius=30, fill='#bfd9e6')
        for y in (95, 120, 145):
            d.line((35, y, 280, y), fill='#d6e7ee', width=7)
        d.ellipse((-130, 410, 550, 720), fill='#9bc9b2')
        d.arc((-76, 443, 465, 712), 180, 345, fill='#e6f2e9', width=5)
    else:
        for y in (100, 158, 420):
            d.arc((-90, y, 235, y+70), 8, 170, fill='#b7dce5', width=5)
            d.arc((185, y+20, 390, y+83), 185, 350, fill='#b7dce5', width=5)
        for x, y, r in [(38, 250, 9), (278, 215, 6), (48, 330, 5)]:
            d.ellipse((x-r, y-r, x+r, y+r), outline='#e2f5f7', width=3)
    im.alpha_composite(details.resize((width, height), Image.Resampling.LANCZOS))
    return im


def draw_mascot(theme, pose, width=400, height=480):
    """Draw one transparent animal pose, with a shared body and face design."""
    if theme not in THEMES or pose not in POSES:
        raise ValueError(f'Unknown theme or pose: {theme}/{pose}')
    if width < 1 or height < 1:
        raise ValueError('Image dimensions must be positive.')
    im = Image.new('RGBA', (800, 960))
    d = ImageDraw.Draw(im)
    outline = '#344d57'
    color, accent = {
        'dino_space': ('#78bd92', '#d8edd0'),
        'rabbit_forest': ('#f0e5dc', '#f5c5bd'),
        'dog_stadium': ('#d5a772', '#a97750'),
        'fox_ocean': ('#eaa16d', '#f8e8d2'),
    }[theme]

    def box(coords):
        return tuple(round(v*2) for v in coords)

    def oval(coords, fill, edge=outline, line=3):
        d.ellipse(box(coords), fill=fill, outline=edge, width=line*2)

    def poly(points, fill, edge=outline, line=3):
        pts = [tuple(round(v*2) for v in point) for point in points]
        d.polygon(pts, fill=fill)
        if edge:
            d.line(pts+[pts[0]], fill=edge, width=line*2, joint='curve')

    def stroke(points, fill, line):
        d.line([tuple(round(v*2) for v in point) for point in points],
               fill=fill, width=line*2, joint='curve')

    # Tail, feet, and body remain consistent across all four gestures.
    if theme == 'dino_space':
        poly([(137, 358), (46, 344), (90, 310), (81, 292), (166, 324)], color)
        for x, y in [(90, 307), (69, 327)]:
            poly([(x, y), (x-10, y-18), (x+18, y-4)], accent)
    elif theme == 'fox_ocean':
        oval((247, 302, 364, 424), color)
        poly([(333, 312), (363, 353), (339, 369), (312, 346)], accent, None)
    oval((113, 400, 186, 454), color)
    oval((213, 400, 286, 454), color)
    oval((107, 245, 292, 435), color)
    oval((142, 290, 257, 414), '#f8eddc', None)
    gestures = {
        'idle': ([(132, 305), (99, 334)], [(270, 305), (306, 334)]),
        'thinking': ([(132, 305), (99, 334)], [(270, 312), (294, 286), (276, 250)]),
        'pointing': ([(132, 305), (99, 334)], [(270, 306), (314, 281), (351, 245)]),
        'celebrating': ([(132, 304), (91, 267), (67, 219)], [(270, 304), (309, 267), (334, 219)]),
    }
    for points in gestures[pose]:
        stroke(points, outline, 29)
        stroke(points, color, 23)
        x, y = points[-1]
        oval((x-13, y-13, x+13, y+13), color)
    if pose == 'pointing':
        stroke([(350, 244), (363, 232)], outline, 11)
        stroke([(350, 244), (363, 232)], color, 6)
    # Distinct silhouettes make the animals identifiable without text labels.
    if theme == 'rabbit_forest':
        oval((112, 13, 174, 180), color)
        oval((224, 13, 286, 180), color)
        oval((130, 34, 157, 148), accent, None)
        oval((241, 34, 269, 148), accent, None)
    elif theme == 'dog_stadium':
        oval((73, 117, 144, 284), accent)
        oval((256, 117, 327, 284), accent)
    elif theme == 'fox_ocean':
        poly([(100, 159), (102, 62), (177, 129)], color)
        poly([(300, 159), (298, 62), (223, 129)], color)
        poly([(117, 132), (117, 88), (153, 126)], accent, None)
        poly([(283, 132), (283, 88), (247, 126)], accent, None)
    else:
        for points in [[(109, 157), (94, 124), (146, 133)],
                       [(140, 137), (130, 97), (180, 120)],
                       [(174, 124), (176, 82), (214, 119)]]:
            poly(points, accent)
    oval((91, 111, 309, 297), color)
    if theme == 'fox_ocean':
        poly([(105, 216), (184, 240), (200, 269), (216, 240), (295, 216),
              (271, 268), (200, 288), (129, 268)], accent, None)
    elif theme == 'dog_stadium':
        oval((147, 210, 253, 281), '#f8e8d2', None)
    elif theme == 'dino_space':
        oval((146, 207, 290, 280), accent)
    for x in (159, 241):
        oval((x-13, 170, x+13, 203), '#ffffff', None)
        oval((x-7, 177, x+7, 200), outline, None)
        oval((x-4, 178, x, 184), '#ffffff', None)
    oval((189, 221, 211, 237), '#72554e', None)
    d.arc(box((176, 230, 224, 260)), 8, 172, fill=outline, width=5)
    for x in (137, 263):
        oval((x-11, 215, x+11, 226), '#e7ad9d', None)
    if pose == 'thinking':
        for x, y, r in [(315, 107, 5), (335, 87, 8), (357, 60, 13)]:
            oval((x-r, y-r, x+r, y+r), '#fff9df', '#9eb9b8', 2)
    elif pose == 'celebrating':
        for x, y in [(53, 154), (342, 145), (315, 38)]:
            stroke([(x-8, y), (x+8, y)], '#e1aa42', 4)
            stroke([(x, y-8), (x, y+8)], '#e1aa42', 4)
    return im.resize((width, height), Image.Resampling.LANCZOS)
