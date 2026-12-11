from PIL import Image, ImageDraw


def make_app_icon(size: int = 256, active: bool = False) -> Image.Image:
    # Render at 4x for crisp antialiasing
    scale = 4
    s = size * scale
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    pad = int(s * 0.06)
    radius = int(s * 0.20)
    bg_color = (4, 5, 8, 255)

    # Dark squircle base
    draw.rounded_rectangle((pad, pad, s - pad, s - pad), radius=radius, fill=bg_color)

    # Subtle CRT scanlines inside icon
    step_y = max(4, int(s * 0.04))
    for y in range(pad + step_y, s - pad, step_y):
        draw.line((pad + int(s * 0.04), y, s - pad - int(s * 0.04), y), fill=(12, 16, 24, 255), width=max(1, scale))

    # Neon RGB glitch double border (Cyan + Magenta)
    stroke = max(2, int(s * 0.025))
    off = int(s * 0.018)
    draw.rounded_rectangle(
        (pad - off, pad, s - pad - off, s - pad),
        radius=radius,
        outline=(0, 240, 255, 230),
        width=stroke,
    )
    draw.rounded_rectangle(
        (pad + off, pad, s - pad + off, s - pad),
        radius=radius,
        outline=(255, 0, 85, 220),
        width=stroke,
    )

    # RGB Glitch Crescent Moon
    cx, cy = s // 2, s // 2
    r_outer = int(s * 0.27)
    r_inner = int(s * 0.22)
    ox, oy = int(s * 0.11), -int(s * 0.09)
    g_off = int(s * 0.022)

    # Magenta & Cyan glitch layers
    draw.ellipse((cx - r_outer - g_off, cy - r_outer, cx + r_outer - g_off, cy + r_outer), fill=(255, 0, 85, 220))
    draw.ellipse((cx - r_outer + g_off, cy - r_outer, cx + r_outer + g_off, cy + r_outer), fill=(0, 240, 255, 220))
    # Main crisp white/cyan moon
    main_color = (56, 189, 248, 255) if active else (248, 250, 252, 255)
    draw.ellipse((cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer), fill=main_color)

    # Cutout circle
    draw.ellipse((cx - r_inner + ox, cy - r_inner + oy, cx + r_inner + ox, cy + r_inner + oy), fill=bg_color)

    return img.resize((size, size), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    base = make_app_icon(256, active=False)
    base.save(
        "assets/icon.ico",
        format="ICO",
        sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)],
    )
    base.save("assets/icon.png", format="PNG")
    print("Generated assets/icon.ico and assets/icon.png")
