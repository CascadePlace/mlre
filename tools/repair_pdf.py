"""Repair the layout of 'ABSOLUTE MASTER - MLRE1' without retyping anything.

Every text block is the original vector text, re-positioned by drawing the
source page as a Form XObject through a clip rectangle. Gallery drawings are
the original image objects, placed whole.

Coordinates below are "top-based" points (0 = top of a 612x792 page), as
reported by pdftotext -bbox.
"""
import sys
import pikepdf
from pikepdf import Name, Dictionary, Array
import pdfgroups as G

SRC, OUT = sys.argv[1], sys.argv[2]
W, H = 612.0, 792.0
TEXT_GREY = ["0.1333", "0.1333", "0.1333"]

pdf = pikepdf.open(SRC)
N = len(pdf.pages)  # 62
P = lambda n: pdf.pages[n - 1]  # 1-based page access

# ---------------------------------------------------------------- 1. colour
# Some passages were pasted in pure black; the book's body text is #222.
for n in range(2, N):
    pg = P(n)
    ops = pikepdf.parse_content_stream(pg)
    changed = False
    new = []
    for operands, op in ops:
        o = str(op)
        if o in ("rg", "RG") and len(operands) == 3 and all(float(x) == 0.0 for x in operands):
            operands = [pikepdf.Object.parse(v.encode()) for v in TEXT_GREY]
            changed = True
        new.append((operands, op))
    if changed:
        pg.Contents = pdf.make_stream(pikepdf.unparse_content_stream(new))

# ------------------------------------------------------- 2. compose helpers
_groups = {}


def band_form(n, top, bottom):
    """A Form XObject holding ONLY the text groups of page n whose baselines all
    fall within [top, bottom]. Nothing outside the band is carried along, so no
    hidden duplicate text ends up in the file."""
    if n not in _groups:
        _groups[n] = G.groups(P(n))
    prefix, gs = _groups[n]
    keep = []
    for g in gs:
        k = G.kind(g)
        if "T" not in k or "Do" in k:
            continue  # white background boxes and images are not needed
        b = G.baselines(g)
        if b and top <= min(b) and max(b) <= bottom:
            keep.extend(g)
    drop = {"BDC", "BMC", "EMC", "MP", "DP"}  # tagging only; keeps nesting valid
    ops = [x for x in prefix if str(x[1]) not in drop] + [x for x in keep if str(x[1]) not in drop]
    content = pikepdf.unparse_content_stream(ops)
    fx = pdf.make_stream(content)
    fx.Type = Name.XObject
    fx.Subtype = Name.Form
    fx.BBox = Array([0, 0, W, H])
    fx.Resources = P(n).Resources
    return fx


def new_page():
    return Dictionary(Type=Name.Page, MediaBox=Array([0, 0, W, H]),
                      Resources=Dictionary(XObject=Dictionary()))


def f(x):
    return f"{x:.3f}".rstrip("0").rstrip(".")


class Composer:
    def __init__(self):
        self.page = new_page()
        self.ops = []
        self.k = 0

    def _name(self, obj):
        self.k += 1
        nm = Name(f"/P{self.k}")
        self.page.Resources.XObject[nm] = obj
        return nm

    def block(self, src, top, bottom, dest_top, scale=1.0, ox=72.0, x0=0.0, x1=W):
        """Copy the band [top, bottom] (and [x0, x1]) of page `src` so its top lands at dest_top."""
        nm = self._name(band_form(src, top, bottom))
        s = scale
        dest_bottom = dest_top + (bottom - top) * s
        tx = ox * (1 - s)
        ty = H - dest_top - s * (H - top)
        self.ops.append(f"q {f(s)} 0 0 {f(s)} {f(tx)} {f(ty)} cm {nm} Do Q")
        return dest_bottom

    def image(self, xobj, box):
        """Fit an image inside box=(left, top, right, bottom), centred."""
        l, t, r, b = box
        iw, ih = float(xobj.Width), float(xobj.Height)
        s = min((r - l) / iw, (b - t) / ih)
        w, h = iw * s, ih * s
        x = l + (r - l - w) / 2
        y_top = t + (b - t - h) / 2
        nm = self._name(xobj)
        self.ops.append(f"q {f(w)} 0 0 {f(h)} {f(x)} {f(H - y_top - h)} cm {nm} Do Q")

    def number(self, label):
        """Draw a page number like the book's (11pt, right edge at x=540, #222)."""
        if "/Font" not in self.page.Resources:
            self.page.Resources.Font = Dictionary(
                Helv=Dictionary(Type=Name.Font, Subtype=Name.Type1, BaseFont=Name.Helvetica,
                                Encoding=Name.WinAnsiEncoding))
        width = 0.556 * 11 * len(label)  # Helvetica digits are 556 units wide
        self.ops.append(f"q 0.1333 0.1333 0.1333 rg BT /Helv 11 Tf {f(540 - width)} {f(H - 737.0)} Td ({label}) Tj ET Q")

    def finish(self):
        self.page.Contents = pdf.make_stream(("\n".join(self.ops)).encode())
        return pdf.make_indirect(self.page)


PAD = 3.0          # breathing room around clipped text bands
NUM = (722.0, 760.0)  # band holding the printed page number
NUM_X = (500.0, 560.0)
TITLE_TOP = 396.0 - 11.0  # chapter title vertically centred


def title_page(src, top, bottom, pad_top=PAD):
    c = Composer()
    c.block(src, top - pad_top, bottom + PAD, TITLE_TOP - pad_top)
    return c.finish()


def body_without(src, keep_until, number=True):
    """Page `src` with everything below keep_until removed (page number kept)."""
    c = Composer()
    c.block(src, 0, keep_until, 0)
    if number:
        c.block(src, *NUM, NUM[0], x0=NUM_X[0], x1=NUM_X[1])
    return c.finish()


# Heading bands (top, bottom) measured with pdftotext -bbox.
CH1 = (2, 72.7, 95.0)
CH2 = (13, 684.5, 706.9)
CH3 = (22, 642.9, 665.3)
CH4 = (33, 636.1, 658.5)
CH5 = (45, 652.2, 674.5)
EPI = (55, 638.4, 660.7)
ART = (57, 653.7, 676.0)
ACK = (60, 637.5, 659.9)

new = {}

# Chapter 1: title page + page 2 without its heading.
new["ch1_title"] = title_page(*CH1)
c = Composer(); c.block(2, 110.0, 720.0, 110.0); c.block(2, *NUM, NUM[0], x0=NUM_X[0], x1=NUM_X[1]); new["p2"] = c.finish()

# Chapters 2 and 5 already have their own page: centre the heading, drop the number.
new["p13"] = title_page(*CH2)
new["p45"] = title_page(*CH5)

# Chapter 3 and the Epilogue: heading sat at the bottom of the previous chapter.
new["p22"] = body_without(22, 638.0)
new["ch3_title"] = title_page(*CH3)
new["p55"] = body_without(55, 634.0)
new["epi_title"] = title_page(*EPI)

# Chapter 4: heading and the chapter's first line sat at the bottom of page 33.
new["p33"] = body_without(33, 636.0 - PAD)
new["ch4_title"] = title_page(*CH4, pad_top=0.0)
c = Composer()
line_bottom = c.block(33, 691.1 - PAD, 706.7 + PAD, 72.0 - PAD)      # "For a few days, ..."
body_top = line_bottom + 12.0                                          # one blank line, like the book
src_top, src_bottom = 86.0, 718.0
scale = (718.0 - body_top) / (src_bottom - src_top)
c.block(34, src_top, src_bottom, body_top, scale=scale)
c.block(34, *NUM, NUM[0], x0=NUM_X[0], x1=NUM_X[1])
new["p34"] = c.finish()
print(f"page 34 body scaled to {scale:.3f}")

# Epilogue ends on page 57: keep its text, drop the stray gallery heading/images.
# (its printed number "56" was hidden under a drawing in the original, so redraw it)
c = Composer(); c.block(57, 0, 320.0, 0); c.number("56"); new["p57"] = c.finish()

# Art Gallery: heading at the top, then each drawing whole, one per page.
def page_images(n):
    """Images in the order the original page draws them (= reading order)."""
    pg = P(n); seen = []
    for operands, op in pikepdf.parse_content_stream(pg):
        if str(op) == "Do":
            xo = pg.Resources.XObject[operands[0]]
            if xo.get("/Subtype") == Name.Image and operands[0] not in seen:
                seen.append(operands[0])
    return [pg.Resources.XObject[k] for k in seen]

drawings = page_images(57) + page_images(58) + page_images(59)
assert len(drawings) == 5, len(drawings)
gallery = []
for i, img in enumerate(drawings):
    c = Composer()
    if i == 0:
        hb = c.block(ART[0], ART[1] - PAD, ART[2] + PAD, 72.0 - PAD)
        c.image(img, (72.0, hb + 28.0, W - 72.0, H - 72.0))
    else:
        c.image(img, (72.0, 72.0, W - 72.0, H - 72.0))
    gallery.append(c.finish())

# Acknowledgements on one page: heading at the top, then the text.
c = Composer()
y = c.block(60, ACK[1] - PAD, ACK[2] + PAD, 72.0 - PAD)
y = c.block(60, 684.8 - PAD, 716.5 + PAD, y + 18.0)
c.block(61, 80.0, 430.0, y + 6.0)
new["ack"] = c.finish()

# ------------------------------------------------------------ 3. assemble
order = [P(1), new["ch1_title"], new["p2"]]
order += [P(n) for n in range(3, 13)]
order += [new["p13"]]
order += [P(n) for n in range(14, 22)]
order += [new["p22"], new["ch3_title"]]
order += [P(n) for n in range(23, 33)]
order += [new["p33"], new["ch4_title"], new["p34"]]
order += [P(n) for n in range(35, 45)]
order += [new["p45"]]
order += [P(n) for n in range(46, 55)]
order += [new["p55"], new["epi_title"], P(56), new["p57"]]
order += gallery
order += [new["ack"], P(N)]

out = pikepdf.new()
for pg in order:
    obj = pg.obj if isinstance(pg, pikepdf.Page) else pg
    out.pages.append(pikepdf.Page(obj))
out.docinfo = out.copy_foreign(pdf.docinfo) if pdf.trailer.get("/Info") else out.docinfo
out.save(OUT, compress_streams=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)
print("pages:", len(order))
