"""Rasterise the UI fonts into LVGL v8 `lv_font_fmt_txt` C sources (4 bpp, plain bitmaps).

Stands in for lv_font_conv: FreeType (via Pillow) renders each glyph, this script packs the
bitmaps and metrics. No kerning table -- lumen's tracking (letter-spacing) is applied by
trimming every advance instead, which is what the CSS does too.

The typeface is Inter, the open design closest to Apple TV's SF Pro. Its variable font gives
every weight below, and its optical-size axis follows the pixel size, as SF's does on tvOS.
Digits are Inter's tabular figures (OpenType `tnum`): the clocks change digits in place, and
proportional ones moved everything after them sideways. `tnum` needs Pillow built with libraqm;
without it Pillow refuses the `features` argument.

usage: make_fonts.py <InterVariable.ttf> <out .c> <out .h>
"""
import sys
from PIL import Image, ImageDraw, ImageFont

TTF, OUT_C, OUT_H = sys.argv[1], sys.argv[2], sys.argv[3]

ASCII = [chr(c) for c in range(0x20, 0x7F)]
EXTRA = ["°", "·", "–", "—", "…"]
LATIN1 = [chr(c) for c in range(0xC0, 0x100)]   # city names: Zürich, São Paulo
CAPS = [" "] + [chr(c) for c in range(ord("0"), ord("9") + 1)] + [chr(c) for c in range(ord("A"), ord("Z") + 1)]

UI = ASCII + EXTRA + LATIN1

# (name, weight, px, tracking in em, charset).
# Every UI text uses one of tvOS's built-in text styles (HIG > Typography > tvOS): its size and its
# weight, Medium (500), or Bold (700) for the emphasized variant. Caption 2 is also tvOS's 23 px minimum.
FONTS = [
    ("font_title1", 500, 76, -0.020, ASCII),
    ("font_title1_bold", 700, 76, -0.020, ASCII + EXTRA),
    ("font_title2", 500, 57, -0.020, ASCII + EXTRA),
    ("font_title3", 500, 48, -0.020, UI),
    ("font_title3_bold", 700, 48, -0.020, ASCII + EXTRA),
    ("font_headline", 500, 38, -0.015, UI),
    ("font_callout", 500, 31, -0.012, UI),
    ("font_body", 500, 29, -0.011, UI),
    ("font_body_bold", 700, 29, -0.011, ASCII + EXTRA),
    ("font_caption1", 500, 25, -0.011, UI),
    ("font_caption2", 500, 23, -0.010, UI + list("◀▶▲▼")),
    # Settings > Clock > Weight: the status clock is Callout at the weight the user picked. Light is
    # the user's choice, not a tvOS weight. Bold is Callout's emphasized weight.
    ("font_callout_light", 300, 31, -0.012, ASCII + EXTRA),
    ("font_callout_bold", 700, 31, -0.012, ASCII + EXTRA),
    # Display faces, outside the text scale: clock numerals and monograms are drawn far above
    # Title 1 at lumen's sizes, and carry only the glyphs each one shows.
    ("font_96b", 700, 96, 0.0, CAPS),               # 1.1.4 .switcher__art monogram
    ("font_64s", 600, 64, 0.0, CAPS),               # tile__monogram
    ("sb_time", 800, 460, -0.045, list("0123456789:")),          # .sb__time 460/800
    ("sb_time_light", 300, 440, -0.040, list("0123456789:")),    # solar .sb__time--light 440/300
    ("sb_temp", 700, 420, -0.040, list("0123456789-°—")),  # .sb__temp 420/700
    ("sb_small", 650, 120, -0.020, list("0123456789: AMP")),    # .sb__time--small, .ambient clock 120/650
    ("sb_period", 500, 80, 0.0, list(" AMP")),                   # .sb__period 80/500
    ("sb_numeral", 500, 80, 0.0, list("0123456789")),            # analog numerals
    ("font_32n", 400, 32, 0.0, list(" AMP")),                   # .ambient clock__period 32/400
    # Settings > Clock > Layout: Stacked, the status clock's big time
    ("clk_104l", 300, 104, -0.010, list("0123456789: ")),        # clock-stacked .clock__time 104
    ("clk_104s", 600, 104, -0.010, list("0123456789: ")),        #   (600 is the stacked default)
    ("clk_104b", 700, 104, -0.010, list("0123456789: ")),
    ("clk_84s", 600, 84, -0.010, ASCII),                         # stacked .clock__sec / __date (.8em)
    ("font_36m", 500, 36, -0.012, list(" AMP")),                # stacked .clock__period 36
]


def pack4(img):
    """Pack an 8-bit coverage image into continuous 4 bpp (LVGL plain format)."""
    px = img.tobytes()
    out, acc, n = bytearray(), 0, 0
    for v in px:
        acc = (acc << 4) | (v >> 4)
        n += 1
        if n == 2:
            out.append(acc)
            acc, n = 0, 0
    if n:
        out.append(acc << 4)
    return out


# Glyphs are drawn SS times larger and box-filtered down, which gives exact area coverage instead
# of FreeType's hinted 1x raster. No stem dilation: the macOS-style thickening of white text made
# it heavy and blurred once the TV scales 1080p up to its 4K panel, unlike tvOS's own text.
SS = 10
TNUM = ["tnum"]   # digits only: Inter's tnum also widens the space, hyphen and brackets


def inter(weight, px, size):
    f = ImageFont.truetype(TTF, size)
    f.set_variation_by_axes([max(14, min(32, px)), weight])   # opsz 14..32, wght
    return f


def build(name, weight, px, track, chars):
    font = inter(weight, px, px)
    big = inter(weight, px, px * SS)   # the optical size of the real pixel size, not of the 10x master
    ascent, descent = font.getmetrics()
    chars = sorted(set(chars), key=ord)
    bitmap, dscs = bytearray(), ["{.bitmap_index = 0, .adv_w = 0, .box_w = 0, .box_h = 0, .ofs_x = 0, .ofs_y = 0}"]
    for ch in chars:
        feats = TNUM if ch.isdigit() else None
        adv = max(0, round((font.getlength(ch, features=feats) + track * px) * 16))
        l, t, r, b = font.getbbox(ch, anchor="ls", features=feats)
        if r - l <= 0 or b - t <= 0:
            dscs.append(f"{{.bitmap_index = {len(bitmap)}, .adv_w = {adv}, .box_w = 0, .box_h = 0, .ofs_x = 0, .ofs_y = 0}}")
            continue
        # 2 px of margin: the unhinted outline may reach past the 1x box
        x0, y0, w, h = l - 2, t - 2, r - l + 4, b - t + 4
        hi = Image.new("L", (w * SS, h * SS), 0)
        ImageDraw.Draw(hi).text((-x0 * SS, -y0 * SS), ch, font=big, fill=255, anchor="ls", features=feats)
        img = hi.resize((w, h), Image.BOX)
        bl, bt, br, bb = img.getbbox()
        img = img.crop((bl, bt, br, bb))
        dscs.append(f"{{.bitmap_index = {len(bitmap)}, .adv_w = {adv}, .box_w = {br - bl}, .box_h = {bb - bt}, "
                    f".ofs_x = {x0 + bl}, .ofs_y = {-(y0 + bb)}}}")
        bitmap += pack4(img)

    codes = [ord(c) for c in chars]
    # One sparse cmap covers both ASCII and the handful of extras.
    ulist = ", ".join(str(c - codes[0]) for c in codes)
    rows = [", ".join(f"0x{v:02x}" for v in bitmap[i:i + 24]) for i in range(0, len(bitmap), 24)]
    return f"""
/* {name}: Inter {weight}, {px}px */
static const uint8_t {name}_bitmap[] = {{
    {(","+chr(10)+"    ").join(rows) or "0"}
}};
static const lv_font_fmt_txt_glyph_dsc_t {name}_glyphs[] = {{
    {(","+chr(10)+"    ").join(dscs)}
}};
static const uint16_t {name}_ulist[] = {{ {ulist} }};
static const lv_font_fmt_txt_cmap_t {name}_cmaps[] = {{
    {{ .range_start = {codes[0]}, .range_length = {codes[-1] - codes[0] + 1}, .glyph_id_start = 1,
      .unicode_list = {name}_ulist, .glyph_id_ofs_list = NULL, .list_length = {len(codes)},
      .type = LV_FONT_FMT_TXT_CMAP_SPARSE_TINY }}
}};
static lv_font_fmt_txt_glyph_cache_t {name}_cache;
static const lv_font_fmt_txt_dsc_t {name}_dsc = {{
    .glyph_bitmap = {name}_bitmap, .glyph_dsc = {name}_glyphs, .cmaps = {name}_cmaps,
    .kern_dsc = NULL, .kern_scale = 0, .cmap_num = 1, .bpp = 4, .kern_classes = 0,
    .bitmap_format = 0, .cache = &{name}_cache
}};
const lv_font_t {name} = {{
    .get_glyph_dsc = lv_font_get_glyph_dsc_fmt_txt, .get_glyph_bitmap = lv_font_get_bitmap_fmt_txt,
    .line_height = {ascent + descent}, .base_line = {descent}, .subpx = LV_FONT_SUBPX_NONE,
    .underline_position = -2, .underline_thickness = 1, .dsc = &{name}_dsc
}};
"""


with open(OUT_C, "w") as f:
    f.write("/* Generated by tools/make_fonts.py from Inter (tools/InterVariable.ttf). Do not edit. */\n")
    f.write('#include "lvgl/lvgl.h"\n')
    for spec in FONTS:
        f.write(build(*spec))
with open(OUT_H, "w") as f:
    f.write("/* Generated by tools/make_fonts.py. */\n#pragma once\n#include \"lvgl/lvgl.h\"\n")
    for spec in FONTS:
        f.write(f"extern const lv_font_t {spec[0]};\n")
print("fonts:", ", ".join(s[0] for s in FONTS))
