#!/usr/bin/env python3
"""Renders assets/globe.gif: rotating dotted Earth with uplink arcs (orthographic projection).
Needs: pip install pillow.   Run: python3 tools/globe.py
Data: Natural Earth 110m land (public domain), tools/data/land.geojson
"""
import json, math, os, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets", "globe.gif")

# ── look & timing ──
W, H, SS = 640, 380, 2            # output size, supersampling
N, DELAY = 72, 80                 # frames, ms per frame  (~5.8 s per rotation)
TILT = math.radians(18)           # viewing latitude
R = 150 * SS
CX, CY_ = (W // 2) * SS, (H // 2 + 2) * SS
BG, CYAN, CYAN2, CYAN3 = (13, 17, 23), (0, 229, 255), (0, 184, 217), (0, 102, 128)
DIM, TXT, AMB = (139, 148, 158), (201, 209, 217), (255, 180, 84)
HOME = ("RU", 61.5, 99.0)        # sector marker: whole country, not a city
HUBS = [("NYC", 40.7, -74.0), ("LON", 51.5, -0.1), ("TYO", 35.7, 139.7), ("SYD", -33.9, 151.2), ("CPT", -33.9, 18.4), ("SAO", -23.5, -46.6)]
START_LON = 70.0

font = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", s * SS)
F_S, F_M, F_B = font(11), font(13), ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 15 * SS)

# ── land mask → dot lattice ──
def land_mask(w=1440, h=720):
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
    gj = json.load(open(os.path.join(HERE, "data", "land.geojson")))
    for ft in gj["features"]:
        g = ft["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for poly in polys:
            for k, ring in enumerate(poly):
                pts = [((lo + 180) / 360 * w, (90 - la) / 180 * h) for lo, la in ring]
                d.polygon(pts, fill=255 if k == 0 else 0)
    return m

def lattice(n=7000):
    m = land_mask(); w, h = m.size; px = m.load(); out = []
    ga = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        lat = math.degrees(math.asin(1 - 2 * (i + .5) / n)); lon = ((math.degrees(ga * i) + 180) % 360) - 180
        if px[min(w - 1, int((lon + 180) / 360 * w)), min(h - 1, int((90 - lat) / 180 * h))] > 128:
            out.append((lat, lon))
    return out

def view(lat, lon, lon0):
    """unit-sphere view coords: x right, y up, z toward viewer"""
    p, l, dl = math.radians(lat), math.radians(lon), math.radians(lon - lon0)
    return (math.cos(p) * math.sin(dl),
            math.cos(TILT) * math.sin(p) - math.sin(TILT) * math.cos(p) * math.cos(dl),
            math.sin(TILT) * math.sin(p) + math.cos(TILT) * math.cos(p) * math.cos(dl))

def vec(lat, lon):
    p, l = math.radians(lat), math.radians(lon)
    return (math.cos(p) * math.cos(l), math.cos(p) * math.sin(l), math.sin(p))

def to_view(v, lon0):
    lat = math.degrees(math.asin(max(-1, min(1, v[2])))); lon = math.degrees(math.atan2(v[1], v[0]))
    return view(lat, lon, lon0)

def scr(x, y, r=1.0):
    return CX + R * r * x, CY_ - R * r * y

def arc_points(a, b, steps=60):
    A, B = vec(*a), vec(*b)
    om = math.acos(max(-1, min(1, sum(i * j for i, j in zip(A, B)))))
    pts = []
    for k in range(steps + 1):
        t = k / steps
        s = [(math.sin((1 - t) * om) * A[i] + math.sin(t * om) * B[i]) / math.sin(om) for i in range(3)]
        pts.append((s, 1 + 0.32 * math.sin(math.pi * t) * min(1, om / 1.6)))
    return pts

# ── static background (panel, ocean disc, atmosphere, stars) ──
def background():
    img = Image.new("RGB", (W * SS, H * SS), BG); d = ImageDraw.Draw(img)
    rnd = random.Random(7)
    for _ in range(70):
        x, y = rnd.randrange(W * SS), rnd.randrange(H * SS)
        if (x - CX) ** 2 + (y - CY_) ** 2 > (R * 1.25) ** 2:
            c = rnd.choice([35, 50, 70]); d.ellipse([x, y, x + SS, y + SS], fill=(c, c + 8, c + 14))
    glow = Image.new("RGB", img.size, (0, 0, 0)); g = ImageDraw.Draw(glow)
    for i, a in enumerate(range(26, 0, -1)):
        rr = R * (1 + a * 0.012); c = int(70 * (1 - a / 26) ** 2)
        g.ellipse([CX - rr, CY_ - rr, CX + rr, CY_ + rr], fill=(0, int(c * .9), c))
    glow = glow.filter(ImageFilter.GaussianBlur(10 * SS))
    img = Image.blend(img, Image.composite(glow, img, Image.new("L", img.size, 255)), 0.0)
    from PIL import ImageChops
    img = ImageChops.add(img, glow)
    d = ImageDraw.Draw(img)
    for i in range(R, 0, -3 * SS):               # ocean disc gradient
        t = i / R; c = (int(6 + 8 * (1 - t)), int(18 + 22 * (1 - t) ** 1.5), int(26 + 28 * (1 - t)))
        d.ellipse([CX - i, CY_ - i, CX + i, CY_ + i], fill=c)
    d.ellipse([CX - R, CY_ - R, CX + R, CY_ + R], outline=CYAN2, width=2)
    d.ellipse([CX - R - 8 * SS, CY_ - R - 8 * SS, CX + R + 8 * SS, CY_ + R + 8 * SS], outline=(0, 70, 90), width=1)
    return img

def hud_static(img):
    d = ImageDraw.Draw(img)
    d.rectangle([SS, SS, W * SS - SS, H * SS - SS], outline=(18, 48, 58), width=2)
    for (x, y, sx, sy) in [(14, 14, 1, 1), (W - 14, 14, -1, 1), (14, H - 14, 1, -1), (W - 14, H - 14, -1, -1)]:
        x, y = x * SS, y * SS
        d.line([(x, y + sy * 26 * SS), (x, y), (x + sx * 26 * SS, y)], fill=CYAN, width=3)
    d.text((34 * SS, 34 * SS), "ORBITAL VIEW", font=F_B, fill=CYAN)
    d.text((34 * SS, 56 * SS), "EARTH // WGS84", font=F_S, fill=DIM)
    d.text((34 * SS, (H - 62) * SS), "SECTOR", font=F_S, fill=DIM)
    d.text((34 * SS, (H - 46) * SS), "RU // meatspace", font=F_M, fill=AMB)
    rx = (W - 34) * SS
    d.text((rx, 34 * SS), "UPLINKS", font=F_B, fill=CYAN, anchor="ra")
    d.text((rx, 56 * SS), "6 nodes", font=F_S, fill=DIM, anchor="ra")
    return img

# ── render ──
def main():
    land = lattice(); print("land dots:", len(land))
    base = hud_static(background())
    arcs = [(HOME[1:], h[1:], arc_points(HOME[1:], h[1:]), i / len(HUBS)) for i, h in enumerate(HUBS)]
    frames = []
    for f in range(N):
        t = f / N; lon0 = START_LON - 360 * t
        img = base.copy().convert("RGBA")
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        # graticule
        for lat in range(-60, 90, 30):
            seg = []
            for lo in range(-180, 181, 6):
                x, y, z = view(lat, lo, lon0)
                if z > 0: seg.append(scr(x, y))
                elif len(seg) > 1: d.line(seg, fill=(0, 184, 217, 26), width=SS); seg = []
                else: seg = []
            if len(seg) > 1: d.line(seg, fill=(0, 184, 217, 26), width=SS)
        for lo in range(-180, 180, 30):
            seg = []
            for la in range(-90, 91, 6):
                x, y, z = view(la, lo, lon0)
                if z > 0: seg.append(scr(x, y))
                elif len(seg) > 1: d.line(seg, fill=(0, 184, 217, 26), width=SS); seg = []
                else: seg = []
            if len(seg) > 1: d.line(seg, fill=(0, 184, 217, 26), width=SS)
        # land dots (back side faint, front side by depth)
        for lat, lon in land:
            x, y, z = view(lat, lon, lon0)
            if z <= 0:
                px_, py_ = scr(x, y); 
                d.ellipse([px_ - SS * .7, py_ - SS * .7, px_ + SS * .7, py_ + SS * .7], fill=(0, 120, 150, 22))
        for lat, lon in land:
            x, y, z = view(lat, lon, lon0)
            if z > 0:
                px_, py_ = scr(x, y); s = SS * (0.8 + 1.05 * z ** .6); a = int(70 + 185 * z ** .7)
                c = (int(CYAN3[0] + (CYAN[0] - CYAN3[0]) * z), int(CYAN3[1] + (CYAN[1] - CYAN3[1]) * z), int(CYAN3[2] + (CYAN[2] - CYAN3[2]) * z))
                d.ellipse([px_ - s, py_ - s, px_ + s, py_ + s], fill=c + (a,))
        img = Image.alpha_composite(img, lay)
        # arcs + glow
        gl = Image.new("RGBA", img.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
        sharp = Image.new("RGBA", img.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sharp)
        pings = []
        for (a, b, pts, off) in arcs:
            head = ((t + off) % 1.0) / 0.8                  # 0..1 travels, >1 = rest
            proj = []
            for (v, rr) in pts:
                x, y, z = to_view(v, lon0); X, Y = x * rr, y * rr
                vis = not (z < 0 and X * X + Y * Y < 1.0) and (rr * z > 0.0 or X * X + Y * Y > 1.0)
                proj.append((scr(x, y, rr), vis))
            for k in range(len(proj) - 1):
                if proj[k][1] and proj[k + 1][1]:
                    sd.line([proj[k][0], proj[k + 1][0]], fill=(0, 229, 255, 38), width=SS)
            if head <= 1.0:
                hi = head * (len(pts) - 1)
                for k in range(len(proj) - 1):
                    dist = hi - k
                    if 0 <= dist <= 14 and proj[k][1] and proj[k + 1][1]:
                        al = int(255 * (1 - dist / 14)); w_ = int(SS * (1 + 1.6 * (1 - dist / 14)))
                        seg = [proj[k][0], proj[k + 1][0]]
                        gd.line(seg, fill=(0, 229, 255, al), width=w_ * 3); sd.line(seg, fill=(160, 250, 255, al), width=w_)
                k0 = min(len(pts) - 1, int(hi))
                if proj[k0][1]:
                    (hx, hy) = proj[k0][0]; gd.ellipse([hx - 7 * SS, hy - 7 * SS, hx + 7 * SS, hy + 7 * SS], fill=(0, 229, 255, 170))
                    sd.ellipse([hx - 2.2 * SS, hy - 2.2 * SS, hx + 2.2 * SS, hy + 2.2 * SS], fill=(255, 255, 255, 255))
            else:
                pings.append((b, (head - 1.0) / 0.25 if head < 1.25 else None))
        gl = gl.filter(ImageFilter.GaussianBlur(4 * SS))
        img = Image.alpha_composite(Image.alpha_composite(img, gl), sharp)
        d = ImageDraw.Draw(img, "RGBA")
        # hub markers + pings, home marker
        for (nm, la, lo) in HUBS:
            x, y, z = view(la, lo, lon0)
            if z > 0.02:
                px_, py_ = scr(x, y); d.ellipse([px_ - 3 * SS, py_ - 3 * SS, px_ + 3 * SS, py_ + 3 * SS], fill=(0, 229, 255, 255), outline=(255, 255, 255, 200))
                d.text((px_ + 7 * SS, py_ - 6 * SS), nm, font=F_S, fill=(201, 209, 217, 230))
        for (b, ph) in pings:
            if ph is not None:
                x, y, z = view(b[0], b[1], lon0)
                if z > 0.02:
                    px_, py_ = scr(x, y); rr = (4 + 16 * ph) * SS
                    d.ellipse([px_ - rr, py_ - rr, px_ + rr, py_ + rr], outline=(0, 229, 255, int(220 * (1 - ph))), width=2 * SS)
        x, y, z = view(HOME[1], HOME[2], lon0)
        pulse = (t * 4) % 1.0
        if z > 0.02:
            px_, py_ = scr(x, y); rr = (6 + 20 * pulse) * SS
            d.ellipse([px_ - rr, py_ - rr, px_ + rr, py_ + rr], outline=AMB + (int(230 * (1 - pulse)),), width=2 * SS)
            d.ellipse([px_ - 4 * SS, py_ - 4 * SS, px_ + 4 * SS, py_ + 4 * SS], fill=AMB + (255,), outline=(255, 255, 255, 220))
            d.text((px_ + 9 * SS, py_ - 8 * SS), HOME[0], font=F_M, fill=AMB + (255,))
        # live readouts
        lon_c = ((lon0 + 180) % 360) - 180
        d.text((34 * SS, 78 * SS), f"LON {abs(lon_c):05.1f}°{'E' if lon_c >= 0 else 'W'}", font=F_M, fill=TXT + (255,))
        d.text((34 * SS, 96 * SS), f"LAT {math.degrees(TILT):04.1f}°N", font=F_M, fill=TXT + (255,))
        for i, (nm, _, _) in enumerate(HUBS):
            yy = (78 + i * 18) * SS; on = (int((t + arcs[i][3]) % 1.0 / 0.8 * 1) < 1)
            d.text(((W - 34) * SS, yy), f"{nm} ●", font=F_M, fill=(0, 229, 255, 255) if (t + arcs[i][3]) % 1.0 > 0.8 else (90, 110, 120, 255), anchor="ra")
        frames.append(img.convert("RGB").resize((W, H), Image.LANCZOS))
    # one shared palette → no flicker
    sample = Image.new("RGB", (W, H * 4))
    for i, k in enumerate((0, N // 4, N // 2, 3 * N // 4)): sample.paste(frames[k], (0, i * H))
    pal = sample.quantize(colors=48, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    q = [fr.quantize(palette=pal, dither=Image.Dither.NONE) for fr in frames]
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    q[0].save(OUT, save_all=True, append_images=q[1:], duration=DELAY, loop=0, optimize=True, disposal=1)
    print("saved", OUT, round(os.path.getsize(OUT) / 1024), "KB")
    frames[N // 3].save("/tmp/globe_still.png")

if __name__ == "__main__":
    main()
