"""يبني zhoo/data/card_font.py: حروف عربية وإنگليزية جاهزة (بكسلات شفافية) لكتابة الأسماء على صور البطاقات.

يشتغل بس وقت التطوير (يحتاج Pillow)، والناتج ملف Python عادي فالاستضافة ما تحتاج أي مكتبة.
الخط: DejaVu Sans Bold — رخصة حرة تسمح بالاستخدام والتوزيع (Bitstream Vera / DejaVu).
"""
import base64
import struct
import sys
import zlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SIZES = (44, 34, 28, 22, 18)
CHARS = (list(range(0x20, 0x7F)) + [0xB7] + list(range(0x660, 0x66A)) + [0x640]
         + [c for c in range(0xFE70, 0xFEFD) if c != 0xFE75]
         + [0xFB56, 0xFB57, 0xFB58, 0xFB59, 0xFB7A, 0xFB7B, 0xFB7C, 0xFB7D, 0xFB8A, 0xFB8B, 0xFB8E, 0xFB8F,
            0xFB90, 0xFB91, 0xFB92, 0xFB93, 0xFB94, 0xFB95, 0xFBFC, 0xFBFD, 0xFBFE, 0xFBFF])


def build(size: int) -> bytes:
    font = ImageFont.truetype(FONT, size)
    ascent, descent = font.getmetrics()
    out = bytearray(struct.pack("<BBB", size, ascent, descent))
    for cp in CHARS:
        ch = chr(cp)
        adv = round(font.getlength(ch))
        box = font.getbbox(ch)
        if box is None or box[2] <= box[0]:
            out += struct.pack("<IBbbBB", cp, adv, 0, 0, 0, 0)
            continue
        x0, y0, x1, y1 = box
        img = Image.new("L", (x1 - x0, y1 - y0), 0)
        ImageDraw.Draw(img).text((-x0, -y0), ch, font=font, fill=255)
        out += struct.pack("<IBbbBB", cp, adv, x0, y0, img.width, img.height) + img.tobytes()
    return bytes(out)


def main() -> None:
    blobs = {s: base64.b64encode(zlib.compress(build(s), 9)).decode() for s in SIZES}
    lines = ['"""خط البطاقات (مبني من DejaVu Sans Bold بـ scripts/build_card_font.py — لا تعدّله بإيدك)."""', "",
             "FONTS = {"]
    for s, b in blobs.items():
        lines.append(f"    {s}: (")
        for i in range(0, len(b), 100):
            lines.append(f'        "{b[i:i + 100]}"')
        lines.append("    ),")
    lines.append("}")
    path = Path(__file__).resolve().parent.parent / "zhoo" / "data" / "card_font.py"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("✅", path, sum(len(b) for b in blobs.values()) // 1024, "KB")


if __name__ == "__main__":
    sys.exit(main())
