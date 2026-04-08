from __future__ import annotations

import math
import sys
from pathlib import Path

import qrcode
from PIL import Image, ImageDraw, ImageFilter


OUTPUT_PATH = Path(__file__).with_name("qr_cay_sanh.png")


def hex_to_rgb(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))


def lerp_color(start: tuple[int, int, int], end: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(int(s + (e - s) * t) for s, e in zip(start, end))


def draw_linear_gradient(size: int, top: str, bottom: str) -> Image.Image:
    top_rgb = hex_to_rgb(top)
    bottom_rgb = hex_to_rgb(bottom)
    image = Image.new("RGBA", (size, size))
    pixels = image.load()
    for y in range(size):
        t = y / max(size - 1, 1)
        color = lerp_color(top_rgb, bottom_rgb, t)
        for x in range(size):
            pixels[x, y] = (*color, 255)
    return image


def build_qr_image(url: str, module_px: int) -> Image.Image:
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=module_px,
        border=4,
    )
    qr.add_data(url)
    qr.make(fit=True)
    return qr.make_image(fill_color="#14522d", back_color="white").convert("RGBA")


def create_tree_badge(size: int) -> Image.Image:
    badge = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(badge)

    shadow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    shadow_draw = ImageDraw.Draw(shadow)
    shadow_draw.ellipse((8, 10, size - 8, size - 2), fill=(20, 45, 30, 75))
    shadow = shadow.filter(ImageFilter.GaussianBlur(8))
    badge.alpha_composite(shadow)

    draw.ellipse((12, 6, size - 12, size - 18), fill=(255, 255, 255, 236), outline=(203, 235, 210, 255), width=5)
    for cx, cy, radius, color in (
        (0.29, 0.42, 0.19, "#74df73"),
        (0.50, 0.28, 0.21, "#3cc364"),
        (0.70, 0.42, 0.19, "#1f984f"),
        (0.50, 0.52, 0.19, "#2eb15b"),
    ):
        rgb = hex_to_rgb(color)
        x = size * cx
        y = size * cy
        r = size * radius
        draw.ellipse((x - r, y - r, x + r, y + r), fill=(*rgb, 255))

    draw.rounded_rectangle((size * 0.455, size * 0.54, size * 0.545, size * 0.80), radius=size * 0.03, fill=(127, 81, 42, 255))
    draw.arc((size * 0.18, size * 0.14, size * 0.82, size * 0.82), start=202, end=338, fill=(255, 255, 255, 120), width=4)
    return badge


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_qr.py <deploy-url>")

    target_url = sys.argv[1].strip()
    module_px = 24
    qr_image = build_qr_image(target_url, module_px)
    qr_size = qr_image.size[0]
    padding = 90
    canvas_size = qr_size + padding * 2

    background = draw_linear_gradient(canvas_size, "#f4fff4", "#d7f8dc")
    overlay = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
    overlay_draw = ImageDraw.Draw(overlay)
    for i in range(22):
        angle = i * (math.pi / 11)
        cx = canvas_size * 0.5 + math.cos(angle) * (qr_size * 0.63)
        cy = canvas_size * 0.5 + math.sin(angle) * (qr_size * 0.63)
        leaf_w = 16 + (i % 3) * 4
        leaf_h = 10 + (i % 4) * 2
        color = (92, 199, 109, 44) if i % 2 == 0 else (215, 255, 135, 38)
        overlay_draw.ellipse((cx - leaf_w, cy - leaf_h, cx + leaf_w, cy + leaf_h), fill=color)
    background.alpha_composite(overlay)

    qr_x0 = padding
    qr_y0 = padding
    qr_panel = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
    panel_draw = ImageDraw.Draw(qr_panel)
    panel_draw.rounded_rectangle(
        (qr_x0 - 24, qr_y0 - 24, qr_x0 + qr_size + 24, qr_y0 + qr_size + 24),
        radius=40,
        fill=(255, 255, 255, 220),
        outline=(214, 242, 222, 255),
        width=4,
    )

    badge_size = int(qr_size * 0.14)
    badge = create_tree_badge(badge_size)
    badge_pad = 24
    badge_plate = Image.new("RGBA", qr_image.size, (0, 0, 0, 0))
    plate_draw = ImageDraw.Draw(badge_plate)
    plate_left = (qr_size - badge_size) // 2 - badge_pad
    plate_top = (qr_size - badge_size) // 2 - badge_pad
    plate_right = plate_left + badge_size + badge_pad * 2
    plate_bottom = plate_top + badge_size + badge_pad * 2
    plate_draw.rounded_rectangle((plate_left, plate_top, plate_right, plate_bottom), radius=28, fill=(255, 255, 255, 255))
    qr_image.alpha_composite(badge_plate)
    qr_image.alpha_composite(badge, ((qr_size - badge_size) // 2, (qr_size - badge_size) // 2))

    result = background.copy()
    result.alpha_composite(qr_panel)
    result.alpha_composite(qr_image, (qr_x0, qr_y0))
    result.save(OUTPUT_PATH)
    print(f"Saved QR to {OUTPUT_PATH}")
    print(f"Target URL: {target_url}")


if __name__ == "__main__":
    main()
