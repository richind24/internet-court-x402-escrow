from PIL import Image, ImageDraw, ImageFont
import os, textwrap

W, H = 1920, 1080
BG = (13, 16, 24)
FG = (240, 243, 248)
MUT = (160, 170, 185)
RED = (225, 45, 55)
GREEN = (46, 204, 140)
AMBER = (255, 183, 77)
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FM = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
here = os.path.dirname(os.path.abspath(__file__))
assets = os.path.join(here, "assets")

def font(p, s): return ImageFont.truetype(p, s)

def base():
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rectangle([0, H - 14, W, H], fill=RED)
    return im, d

def wrap(d, text, f, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) > width and cur:
            lines.append(cur); cur = w
        else:
            cur = t
    if cur: lines.append(cur)
    return lines

def block(d, text, x, y, f, color=FG, width=1600, lh=1.25):
    for line in wrap(d, text, f, width):
        d.text((x, y), line, font=f, fill=color)
        y += int(f.size * lh)
    return y

def logo_row(im, y=120):
    ic = Image.open(os.path.join(assets, "ic.png")).convert("RGBA").resize((150, 150))
    im.paste(ic, (160, y), ic)
    d = ImageDraw.Draw(im)
    d.text((340, y + 45), "Internet Court", font=font(F, 56), fill=FG)
    def white_logo(img):
        lum = img.convert("L")
        alpha = Image.eval(lum, lambda v: 255 - v)
        out = Image.new("RGBA", img.size, (255, 255, 255, 0))
        out.putalpha(alpha)
        return out
    gl = white_logo(Image.open(os.path.join(assets, "gl.jpg")).crop((60, 60, 560, 160)).resize((500, 100)))
    im.paste(gl, (1050, y + 25), gl)
    x = white_logo(Image.open(os.path.join(assets, "x402.png")).crop((180, 200, 1020, 470)).resize((420, 135)))
    im.paste(x, (1350, y + 150), x)

slides = []

# 1 title
im, d = base(); logo_row(im)
block(d, "Agents pay in seconds.", 160, 470, font(F, 92))
block(d, "Who judges the delivery?", 160, 590, font(F, 92), RED)
block(d, "Internet Court escrow for x402 payments, judged by GenLayer", 160, 760, font(FR, 44), MUT)
slides.append(im)

# 2 payment
im, d = base()
block(d, "1  PAYMENT", 160, 120, font(F, 54), AMBER)
block(d, "Buyer agent pays 0.50 USDC via x402", 160, 230, font(F, 72))
d.rounded_rectangle([160, 400, 1760, 640], 24, fill=(24, 30, 44))
block(d, "MANDATE", 220, 440, font(F, 36), MUT)
block(d, "One-paragraph market brief on blue-chip stocks, with today's direction.", 220, 500, font(FR, 48), FG, 1480)
block(d, "HTTP 402  ->  payment settled  ->  API responds", 160, 730, font(FM, 44), GREEN)
slides.append(im)

# 3 delivery mismatch
im, d = base()
block(d, "2  DELIVERY", 160, 120, font(F, 54), AMBER)
block(d, "What came back:", 160, 230, font(F, 72))
d.rounded_rectangle([160, 380, 1760, 620], 24, fill=(24, 30, 44))
block(d, "\"Frozen chips are on sale this week. Buy-one-get-one on crinkle-cut fries.\"", 220, 450, font(FR, 52), FG, 1480)
block(d, "Blue-chip stocks  !=  frozen chips", 160, 700, font(F, 64), RED)
block(d, "A payment rail cannot judge this. Code alone cannot either.", 160, 810, font(FR, 44), MUT)
slides.append(im)

# 4 escrow + contract
im, d = base()
block(d, "3  ESCROW + JUDGE", 160, 120, font(F, 54), AMBER)
block(d, "Payment held in Internet Court escrow.", 160, 230, font(F, 68))
block(d, "GenLayer Intelligent Contract compares mandate vs delivery. Validators reach consensus on-chain.", 160, 360, font(FR, 48), MUT, 1550)
d.rounded_rectangle([160, 580, 1760, 820], 24, fill=(24, 30, 44))
block(d, "X402CourtEscrow  -  Studionet", 220, 620, font(F, 44), FG)
block(d, "0xF4284F09671bfb4d26F6E9F7C537eD5D7D6e2a93", 220, 700, font(FM, 42), GREEN)
slides.append(im)

# 5 verdict
im, d = base()
block(d, "4  VERDICT", 160, 120, font(F, 54), AMBER)
block(d, "REFUND", 160, 240, font(F, 170), RED)
block(d, "0.50 USDC returns to the buyer.", 160, 470, font(F, 64))
d.rounded_rectangle([160, 600, 1760, 830], 24, fill=(24, 30, 44))
block(d, "On-chain reason: \"The delivery discusses frozen potato chips instead of financial blue-chip stock markets.\"", 220, 650, font(FR, 44), MUT, 1480)
slides.append(im)

# 6 close
im, d = base(); logo_row(im)
block(d, "RELEASE  /  REFUND  /  SPLIT", 160, 470, font(F, 84))
block(d, "Decided by judgment, not just code.", 160, 600, font(F, 64), GREEN)
block(d, "github.com/richind24/internet-court-x402-escrow", 160, 760, font(FM, 44), MUT)
slides.append(im)

for i, im in enumerate(slides, 1):
    im.save(os.path.join(here, f"slide-{i}.png"))
print("slides", len(slides))
