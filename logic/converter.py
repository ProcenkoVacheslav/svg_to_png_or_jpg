import io
import re
from PIL import Image, ImageDraw
import resvg_py


class SVGConverterEngine:
    """Отвечает за рендеринг SVG в RGBA с прозрачностью и подготовку превью."""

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

        def replace_svg_tag(match: re.Match) -> str:
            attrs = match.group(1)
            attrs = re.sub(
                r'\s*\b(?:width|height)\s*=\s*["\'][^"\']*["\']',
                "",
                attrs,
                flags=re.IGNORECASE,
            )
            return f'<svg{attrs} width="{width}" height="{height}">'

        svg_sized = re.sub(
            r"<svg\b([^>]*)>", replace_svg_tag, svg_code, count=1, flags=re.IGNORECASE
        )

        png_bytes = resvg_py.svg_to_bytes(svg_string=svg_sized)
        img = Image.open(io.BytesIO(png_bytes)).convert("RGBA")
        if img.size != (width, height):
            img = img.resize((width, height), Image.Resampling.LANCZOS)
        return img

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
