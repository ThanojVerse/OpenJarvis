import math
from PIL import Image, ImageDraw, ImageFilter

# 4x supersampling for super crisp, smooth anti-aliased edges
S = 1024
CX, CY = S // 2, S // 2

img = Image.new("RGBA", (S, S), (0, 0, 0, 0))

# --- 1. Soft Outer Neon Glow ---
glow_layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow_layer)
gd.ellipse((110, 110, S - 110, S - 110), outline=(0, 229, 255, 190), width=42)
gd.ellipse((240, 240, S - 240, S - 240), outline=(0, 243, 255, 220), width=28)
gd.ellipse((350, 350, S - 350, S - 350), fill=(0, 243, 255, 160))
glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=36))
img = Image.alpha_composite(img, glow_layer)

# --- 2. Dark Matte Obsidian Glass Badge (Squircle/Circle) ---
base = Image.new("RGBA", (S, S), (0, 0, 0, 0))
bd = ImageDraw.Draw(base)
# Outer dark glass body
bd.ellipse((70, 70, S - 70, S - 70), fill=(7, 11, 22, 255))
# Subtle inner gradient ring
for r_off, alpha in [(74, 200), (88, 90), (110, 40)]:
    bd.ellipse((r_off, r_off, S - r_off, S - r_off), outline=(0, 243, 255, alpha), width=6)
img = Image.alpha_composite(img, base)

# --- 3. Precision Segmented Arc Rings & Ticks ---
ui = Image.new("RGBA", (S, S), (0, 0, 0, 0))
ud = ImageDraw.Draw(ui)

# Segmented outer cyan arcs (minimal futuristic look)
for start, end in [(10, 78), (102, 170), (190, 258), (282, 350)]:
    ud.arc((142, 142, S - 142, S - 142), start=start, end=end, fill=(0, 243, 255, 240), width=18)

# Thin accent rose/crimson orbital arcs
for start, end in [(35, 115), (215, 295)]:
    ud.arc((202, 202, S - 202, S - 202), start=start, end=end, fill=(255, 42, 95, 230), width=12)

# Subtle clock-style radial tick marks
for deg in range(0, 360, 15):
    rad = math.radians(deg)
    r_in = 250 if deg % 45 == 0 else 266
    r_out = 290
    x1 = CX + r_in * math.cos(rad)
    y1 = CY + r_in * math.sin(rad)
    x2 = CX + r_out * math.cos(rad)
    y2 = CY + r_out * math.sin(rad)
    color = (0, 243, 255, 235) if deg % 45 == 0 else (160, 220, 255, 120)
    ud.line((x1, y1, x2, y2), fill=color, width=6 if deg % 45 == 0 else 3)

# Inner thin precision ring
ud.ellipse((305, 305, S - 305, S - 305), outline=(0, 243, 255, 190), width=8)

img = Image.alpha_composite(img, ui)

# --- 4. Glowing Minimal Core ---
core_glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
cd = ImageDraw.Draw(core_glow)
cd.ellipse((365, 365, S - 365, S - 365), fill=(0, 243, 255, 220))
core_glow = core_glow.filter(ImageFilter.GaussianBlur(radius=22))
img = Image.alpha_composite(img, core_glow)

core = Image.new("RGBA", (S, S), (0, 0, 0, 0))
kd = ImageDraw.Draw(core)
# Outer diamond/ring energy core
kd.ellipse((382, 382, S - 382, S - 382), fill=(0, 220, 255, 255), outline=(255, 255, 255, 255), width=10)
kd.ellipse((425, 425, S - 425, S - 425), fill=(255, 255, 255, 255))
# Tiny dark minimalist center ring for depth
kd.ellipse((468, 468, S - 468, S - 468), fill=(10, 22, 42, 255))
kd.ellipse((488, 488, S - 488, S - 488), fill=(0, 243, 255, 255))
img = Image.alpha_composite(img, core)

# Downscale smoothly to crisp icon sizes
final = img.resize((256, 256), Image.Resampling.LANCZOS)
final.save(
    "jarvis_icon.ico",
    format="ICO",
    sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)],
)
final.save("jarvis_icon_preview.png", format="PNG")
print("Aesthetic jarvis_icon.ico & preview created!")