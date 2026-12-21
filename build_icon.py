import io
import os
import cairosvg
from PIL import Image

ICON_SVG = """<svg width="512" height="512" viewBox="0 0 512 512" xmlns="http://www.w3.org/2000/svg">
  <rect x="32" y="32" width="448" height="448" rx="96" fill="#1e1e1e" stroke="#00aaff" stroke-width="24"/>
  <circle cx="200" cy="210" r="95" fill="#ff5555" fill-opacity="0.85"/>
  <rect x="210" y="210" width="170" height="170" rx="24" fill="#50fa7b" fill-opacity="0.9"/>
</svg>"""


def main():
    os.makedirs("assets", exist_ok=True)
    png_bytes = cairosvg.svg2png(
        bytestring=ICON_SVG.encode("utf-8"), output_width=512, output_height=512
    )
    assert png_bytes is not None
    img = Image.open(io.BytesIO(png_bytes)).convert("RGBA")

    img.save("assets/icon.png", format="PNG")

    img.save(
        "assets/icon.ico",
        format="ICO",
        sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
    )

    # 3. Набор PNG для macOS (.icns)
    iconset_dir = "assets/icon.iconset"
    os.makedirs(iconset_dir, exist_ok=True)
    for size in (16, 32, 128, 256, 512):
        img.resize((size, size), Image.Resampling.LANCZOS).save(
            f"{iconset_dir}/icon_{size}x{size}.png"
        )
        if size <= 256:
            img.resize((size * 2, size * 2), Image.Resampling.LANCZOS).save(
                f"{iconset_dir}/icon_{size}x{size}@2x.png"
            )


if __name__ == "__main__":
    main()
