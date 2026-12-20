"""Split an ES PNG in two below the outermost combined fragment, repeating the lifeline header on part 2."""
import sys
from PIL import Image
src = sys.argv[1]
im = Image.open(src).convert("RGB")
W, Hh = im.size
px = im.load()

def dark_run(y):  # longest run of dark pixels on row y
    best = run = 0
    for x in range(W):
        r, g, b = px[x, y]
        if r + g + b < 300:
            run += 1; best = max(best, run)
        else:
            run = 0
    return best

def blank(y):  # row with no dark pixels except thin lifeline dashes
    return sum(1 for x in range(W) if sum(px[x, y]) < 450) <= 30

# fragment frames: rows with a dark run over 80 % of the width
frames = [y for y in range(Hh) if dark_run(y) > 0.8 * W]
bottom = max(y for y in frames if y < 0.75 * Hh)  # bottom edge of the LOOP frame
cut = next(y for y in range(bottom + 3, Hh) if blank(y))
# header: lifeline boxes end at the first blank row after the first non-blank band
def filled(y):  # row through the lifeline boxes (their fill is not white)
    return sum(1 for x in range(W) if px[x, y] != (255, 255, 255)) > 0.3 * W
y = 0
while not filled(y): y += 1
while filled(y): y += 1
head = y + 10
p1 = im.crop((0, 0, W, cut + 6))
body = im.crop((0, cut, W, Hh))
p2 = Image.new("RGB", (W, head + body.size[1]), "white")
p2.paste(im.crop((0, 0, W, head)), (0, 0)); p2.paste(body, (0, head))
base = src[:-4]
p1.save(base + " - part 1.png"); p2.save(base + " - part 2.png")
print("cut at", cut, "of", Hh, "header", head, "->", p1.size, p2.size)
