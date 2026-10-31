"""Synthetic scenes for the page-crop tests (S-09 AC-5), drawn here (R-10): each returns the photo, the page drawn
(when its edges are straight) and the boxes of the text drawn, which no crop may cut."""

import hashlib
import math
from collections.abc import Callable

from PIL import Image, ImageChops, ImageDraw, ImageOps

W, H = 900, 1600  # a 9:16 phone photo, portrait
INK, GOLD, NAVY, PAPER, COVER = (30, 30, 30), (205, 172, 92), (38, 44, 70), (247, 246, 242), (92, 34, 30)
BOARD, WOOD, GRAIN = (40, 70, 50), (150, 110, 70), (112, 78, 46)
Box = tuple[int, int, int, int]
Scene = tuple[Image.Image, Box | None, list[Box]]  # the photo, the page drawn (when straight), the text drawn


def surface(colour: tuple[int, int, int] = (214, 208, 196)) -> Image.Image:
    """A table under room light: a gentle gradient of 15 levels and fixed noise of 3."""
    gradient = Image.linear_gradient("L").resize((W, H)).point(lambda value: value // 16)
    noise_bytes = hashlib.shake_256(b"surface").digest(W * H)
    noise = Image.frombytes("L", (W, H), noise_bytes).point(lambda value: value // 64)
    shade = ImageChops.add(gradient, noise)
    return ImageChops.subtract(Image.new("RGB", (W, H), colour), Image.merge("RGB", (shade, shade, shade)))


def lines(draw: ImageDraw.ImageDraw, box: Box, colour: tuple[int, ...], rows: int, *, flush: str = "left") -> list[Box]:
    """Bars of uneven length like lines of text, inside `box`, flush left or right; returns each bar's box."""
    left, top, right, bottom = box
    step, drawn = (bottom - top) // rows, []
    for row in range(rows):
        short = (row % 3) * (right - left) // 8
        y0, y1 = top + row * step + step // 3, top + row * step + step // 2
        bar = (left, y0, right - short, y1) if flush == "left" else (left + short, y0, right, y1)
        draw.rectangle(bar, fill=colour)
        drawn.append(bar)
    return drawn


def mirrored(make: Callable[[], Scene]) -> Callable[[], Scene]:
    """The scene flipped left to right, with its boxes."""

    def flip(box: Box) -> Box:
        return W - box[2], box[1], W - box[0], box[3]

    def scene() -> Scene:
        photo, page, text = make()
        return ImageOps.mirror(photo), flip(page) if page else None, [flip(bar) for bar in text]

    return scene


def dark_page() -> Scene:
    photo, page = surface(), (120, 250, 780, 1350)
    draw = ImageDraw.Draw(photo)
    draw.rectangle(page, fill=NAVY)
    return photo, page, lines(draw, (200, 380, 700, 1220), GOLD, 10)


def white_page_with_a_shadowed_edge() -> Scene:
    photo, page = surface((226, 222, 214)), (110, 230, 790, 1370)
    draw = ImageDraw.Draw(photo)
    for step in range(14):  # a soft shadow cast on the table along the right and bottom edges
        level = 188 + 2 * step
        draw.rectangle((124, 244, 804 - step, 1384 - step), fill=(level, level - 3, level - 8))
    draw.rectangle(page, fill=PAPER)
    return photo, page, lines(draw, (190, 330, 710, 1270), INK, 14)


def open_book(top: int, bottom: int, *, binding: int = 600, bow: int = 200, text: str = "short lines") -> Scene:
    """An open book bound on the right, as an Arabic thesis is: the outer (left) edge at x = 120 is straight; the
    binding side is lifted, so the page's edge there bows out by `bow` px from x = `binding`, the paper shaded towards
    it, and the lifted cover runs on beyond the frame. The top and bottom edges are straight where they are in frame.
    """
    photo = surface()
    draw = ImageDraw.Draw(photo)
    rows = range(max(top, 0), min(bottom, H) + 1, 4)
    edge = [(binding + bow * math.sin(math.pi * (y - top) / (bottom - top)), y) for y in rows]
    draw.rectangle((binding, max(top, 0), W, min(bottom, H)), fill=COVER)
    draw.polygon([(120, max(top, 0)), *edge, (120, min(bottom, H))], fill=PAPER)
    for step in range(16):  # the paper darkens gently towards the binding (2 levels per 5 px: no edge of its own)
        level = 247 - 2 * step
        draw.polygon([(x - 80 + 5 * step, y) for x, y in edge] + edge[::-1], fill=(level, level - 1, level - 5))
    first, last = max(top, 0) + 100, min(bottom, H) - 100
    if text == "short lines":  # narrower than half the photo, so no line reads as a page edge
        return photo, None, lines(draw, (180, first, 560, last), INK, 14)
    # Dense lines flush right that end 8 px from where the binding is nearest, inside the outer quarter: their right
    # ends read as a straight edge, with the lifted binding beyond them.
    return photo, None, lines(draw, (230, first, binding - 8, last), INK, 40, flush="right")


def binding_right() -> Scene:
    return open_book(250, 1700)  # in the frame: the outer edge and the top


def steeply_tilted_page() -> Scene:
    photo, layer = surface(), Image.new("RGBA", (600, 1000), (*NAVY, 255))
    turned = layer.rotate(9, expand=True, resample=Image.Resampling.BICUBIC)
    photo.paste(turned, ((W - turned.width) // 2, (H - turned.height) // 2), turned)
    return photo, None, []


def tilted_page() -> Scene:
    photo, layer = surface(), Image.new("RGBA", (660, 1100), (*NAVY, 255))
    lines(ImageDraw.Draw(layer), (80, 130, 580, 970), (*GOLD, 255), 10)
    turned = layer.rotate(6, expand=True, resample=Image.Resampling.BICUBIC)
    corner = ((W - turned.width) // 2, (H - turned.height) // 2)
    photo.paste(turned, corner, turned)
    return photo, None, [(*corner, corner[0] + turned.width, corner[1] + turned.height)]  # its corners touch this box


def facing_pages() -> Scene:
    photo = surface()
    draw = ImageDraw.Draw(photo)
    draw.rectangle((0, 260, 860, 1340), fill=PAPER)  # the facing page runs off the left border
    draw.rectangle((292, 260, 300, 1340), fill=(150, 146, 140))  # the gutter
    text = lines(draw, (360, 360, 800, 1260), INK, 14) + lines(draw, (30, 360, 250, 1260), INK, 14)
    return photo, None, text


def full_frame_page() -> Scene:
    photo = Image.new("RGB", (W, H), PAPER)
    return photo, None, lines(ImageDraw.Draw(photo), (90, 160, 810, 1440), INK, 20)


def aligned_lines() -> Scene:
    # Thick lines with wide gaps: their aligned left ends cover over half the height in all, but never as one unbroken
    # edge, so they are not a page edge.
    photo = Image.new("RGB", (W, H), PAPER)
    draw, drawn = ImageDraw.Draw(photo), []
    for row, top in enumerate(range(40, 1560, 90)):
        bar = (90, top, 810 - (row % 3) * 90, top + 50)
        draw.rectangle(bar, fill=INK)
        drawn.append(bar)
    return photo, None, drawn


def text_at_the_edge() -> Scene:
    photo = surface()
    draw = ImageDraw.Draw(photo)
    draw.rectangle((150, 250, W, 1350), fill=PAPER)  # the page and its lines run off the right border
    return photo, None, lines(draw, (230, 350, W, 1250), INK, 14)


def no_page() -> Scene:
    return surface(), None, []


def wide_page() -> Scene:
    photo = surface()
    ImageDraw.Draw(photo).rectangle((10, 395, 890, 1205), fill=NAVY)
    return photo, None, []


def page_nearly_filling_the_frame() -> Scene:
    photo = surface()
    ImageDraw.Draw(photo).rectangle((12, 16, 888, 1584), fill=NAVY)
    return photo, None, []


def page_on_its_cover_board() -> Scene:
    # The thesis lies open on its own dark board, which shows 80 px wide around the page, on the table: each side's
    # outermost edge is the board's (board inside, table outside: neither is the page), the next is the page's.
    photo, page = surface(), (170, 300, 730, 1300)
    draw = ImageDraw.Draw(photo)
    draw.rectangle((90, 220, 810, 1380), fill=BOARD)
    draw.rectangle(page, fill=PAPER)
    return photo, page, lines(draw, (240, 400, 660, 1200), INK, 14)


def page_on_a_wooden_table() -> Scene:
    # Short dark streaks of grain, never one long straight line, so the table's texture stays below the print limit.
    photo, page = Image.new("RGB", (W, H), WOOD), (130, 260, 770, 1340)
    draw = ImageDraw.Draw(photo)
    seeds = hashlib.shake_256(b"grain").digest(3 * 900)
    for index in range(900):
        x, y, length = seeds[3 * index] * W // 256, seeds[3 * index + 1] * H // 256, 20 + seeds[3 * index + 2] // 4
        draw.rectangle((x, y, x + length, y + 2), fill=GRAIN)
    draw.rectangle(page, fill=PAPER)
    return photo, page, lines(draw, (200, 360, 700, 1240), INK, 14)


def page_near_the_border() -> Scene:
    # The page's left edge is 70 px in from the photo's border, a dark table beyond it: still room for the margin.
    photo, page = surface((120, 105, 90)), (70, 240, 760, 1360)
    draw = ImageDraw.Draw(photo)
    draw.rectangle(page, fill=PAPER)
    return photo, page, lines(draw, (150, 340, 680, 1260), INK, 14)


def cover_above_the_floor() -> Scene:
    # A dark cover on a light table whose own edge shows below it, the darker floor beyond: the outermost bottom edge
    # is the table's (table inside, floor outside: neither is the cover's board), the next is the cover's.
    photo, page = surface(), (120, 200, 780, 1250)
    draw = ImageDraw.Draw(photo)
    draw.rectangle((0, 1400, W, H), fill=(90, 80, 70))
    draw.rectangle(page, fill=NAVY)
    return photo, page, lines(draw, (200, 330, 700, 1120), GOLD, 10)


def cover_with_a_picture() -> Scene:
    # A light book cover whose middle is mostly a dark picture: the middle third reads as the cover's surface, so its
    # paper edges are not taken for its own and the photo stays whole (no side is cut, nothing is lost).
    photo, page = surface((120, 105, 90)), (150, 250, 750, 1350)
    draw = ImageDraw.Draw(photo)
    draw.rectangle(page, fill=PAPER)
    blotches = Image.frombytes("L", (125, 138), hashlib.shake_256(b"picture").digest(125 * 138))
    picture = blotches.point(lambda value: 30 + value // 4).resize((500, 552), Image.Resampling.NEAREST)
    photo.paste(Image.merge("RGB", (picture, picture.point(lambda value: value + 20), picture)), (200, 598))
    return photo, page, [(200, 598, 700, 1150), *lines(draw, (230, 330, 670, 520), INK, 3)]


def printed_rules() -> Scene:
    # A page that fills the frame, ruled above its header and below its footer: each rule is the outermost line on its
    # side, with paper on both sides of it.
    photo = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(photo)
    rules = [(70, 150, 830, 153), (70, 1450, 830, 1453)]
    for rule in rules:
        draw.rectangle(rule, fill=INK)
    text = lines(draw, (150, 190, 600, 260), INK, 2) + lines(draw, (100, 320, 800, 1320), INK, 24)
    return photo, None, [*rules, *text, *lines(draw, (300, 1360, 600, 1430), INK, 2)]


def white_facing_page() -> Scene:
    # The page in warm light, the facing page across the gutter brighter and cooler, and both printed near the gutter.
    photo = surface()
    draw = ImageDraw.Draw(photo)
    draw.rectangle((0, 240, 820, 1360), fill=(252, 252, 255))  # the facing page runs off the left border
    draw.rectangle((200, 240, 820, 1360), fill=(232, 226, 210))  # the page
    draw.rectangle((198, 240, 202, 1360), fill=(205, 200, 192))  # the gutter
    text = lines(draw, (250, 340, 770, 1260), INK, 14) + lines(draw, (40, 340, 170, 1260), INK, 14)
    return photo, None, text


def shadow_inside_the_right_edge(steps: int) -> Scene:
    # The paper darkens from 245 to 150 over the 5 * `steps` px inside its right edge (the page curls there), a dark
    # table beyond.
    photo, page = surface((120, 105, 90)), (120, 250, 780, 1350)
    draw = ImageDraw.Draw(photo)
    draw.rectangle(page, fill=PAPER)
    for step in range(steps):
        level = 245 - 95 * (step + 1) // steps
        draw.rectangle((780 - 5 * (steps - step), 250, 780, 1350), fill=(level, level - 1, level - 5))
    return photo, page, lines(draw, (200, 350, 640, 1250), INK, 14)
