from PIL import Image, ImageDraw


def make_app_icon(size: int = 256, active: bool = False) -> Image.Image:
    # Render at 4x for crisp antialiasing
    scale = 4
    s = size * scale
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Rounded square (squircle-like) dark background
    pad = int(s * 0.06)
    radius = int(s * 0.22)
    bg_color = (14, 15, 20, 255)
    border_color = (56, 189, 248, 255) if active else (70, 75, 90, 255)
    draw.rounded_rectangle(
        (pad, pad, s - pad, s - pad),
        radius=radius,
        fill=bg_color,
        outline=border_color,
        width=max(2, int(s * 0.03)),
    )

    # Minimalist crescent moon
    cx, cy = s // 2, s // 2
    r_outer = int(s * 0.28)
    moon_color = (56, 189, 248, 255) if active else (240, 244, 248, 255)
    draw.ellipse((cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer), fill=moon_color)

    # Cutout circle for crisp crescent
    r_inner = int(s * 0.23)
    ox, oy = int(s * 0.11), -int(s * 0.09)
    draw.ellipse(
        (cx - r_inner + ox, cy - r_inner + oy, cx + r_inner + ox, cy + r_inner + oy),
        fill=bg_color,
    )

    # Tiny accent star
    sx, sy = cx + int(s * 0.16), cy - int(s * 0.14)
    sr = max(2, int(s * 0.035))
    draw.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(56, 189, 248, 255))

    return img.resize((size, size), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    base = make_app_icon(256, active=False)
    base.save(
        "icon.ico",
        format="ICO",
        sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)],
    )
    print("Generated icon.ico")
