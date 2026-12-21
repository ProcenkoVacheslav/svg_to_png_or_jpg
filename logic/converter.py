import io
import re
import cairosvg
from PIL import Image, ImageDraw


class SVGConverterEngine:
    @staticmethod
    def strip_white_background(svg_code: str) -> str:
        pattern = r'<rect\b[^>]*\bwidth=["\'](?:100%|\d+)["\'][^>]*\bheight=["\'](?:100%|\d+)["\'][^>]*\bfill=["\'](?:#fff|#ffffff|white)["\'][^>]*/?>'
        return re.sub(pattern, "", svg_code, count=1, flags=re.IGNORECASE)

    @classmethod
    def svg_to_rgba(
        cls, svg_code: str, width: int, height: int, auto_transparent: bool = True
    ) -> Image.Image:
        if auto_transparent:
            svg_code = cls.strip_white_background(svg_code)
        png_bytes = cairosvg.svg2png(
            bytestring=svg_code.encode("utf-8"),
            output_width=width,
            output_height=height,
        )

        assert png_bytes is not None
        return Image.open(io.BytesIO(png_bytes)).convert("RGBA")

    @staticmethod
    def create_checkerboard(
        width: int, height: int, cell_size: int = 12
    ) -> Image.Image:
        img = Image.new("RGBA", (width, height), (255, 255, 255, 255))
        draw = ImageDraw.Draw(img)
        for y in range(0, height, cell_size):
            for x in range(0, width, cell_size):
                if (x // cell_size + y // cell_size) % 2 == 1:
                    draw.rectangle(
                        [x, y, x + cell_size, y + cell_size], fill=(200, 200, 200, 255)
                    )

        return img

    @classmethod
    def make_preview(
        cls, rgba_img: Image.Image, max_size: tuple[int, int], fmt: str
    ) -> Image.Image:
        preview = rgba_img.copy()
        preview.thumbnail(max_size, Image.Resampling.LANCZOS)

        if fmt == "PNG":
            bg = cls.create_checkerboard(preview.width, preview.height)
            return Image.alpha_composite(bg, preview)

        bg = Image.new("RGBA", preview.size, (255, 255, 255, 255))
        return Image.alpha_composite(bg, preview).convert("RGB")

    @staticmethod
    def save(rgba_img: Image.Image, file_path: str, fmt: str) -> None:
        if fmt == "PNG":
            rgba_img.save(file_path, format="PNG")
        else:
            bg = Image.new("RGBA", rgba_img.size, (255, 255, 255, 255))
            rgb_img = Image.alpha_composite(bg, rgba_img).convert("RGB")
            rgb_img.save(file_path, format="JPEG", quality=95)
