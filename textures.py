import struct
import os

from pathlib import Path
from typing import Optional
from PIL import Image, PngImagePlugin

from config import RESOURCE_TYPES, MOD_NAME

# todo: this is hard as fuck to read whopse let's fix that later tho
# --------------------------------------------------------------

RESOURCE_INFO = {
    "select": {
        "size": (512, 500),
        "final_size": None, # select doesn't rescale
    },
    "tab": {
        "size": (358, 128),
        "final_size": (150, 54),
    },
    "round": {
        "size": (284, 284),
        "final_size": (150, 150),
    }
}

def apply_mask(size: tuple[int, int], mask_path: str | Path, image_path: str | Path, output_path: str | Path, image_offset: tuple[int, int] = (1, 1), image_scale: float = 1.0, image_rotation: float = 0.0, final_size: Optional[tuple[int, int]] = None) -> None:
    mask = Image.open(mask_path).convert("RGBA")
    image = Image.open(image_path).convert("RGBA")

    if image_scale != 1.0:
        new_size = (int(image.width * image_scale), int(image.height * image_scale))
        image = image.resize(new_size, Image.Resampling.LANCZOS)

    if image_rotation != 0:
        image = image.rotate(-image_rotation, expand=True, resample=Image.Resampling.BICUBIC)

    img_x = -image_offset[0] + (mask.width - image.width) // 2
    img_y = -image_offset[1] + (mask.height - image.height) // 2

    masked_result = Image.new('RGBA', mask.size)
    for x in range(mask.width):
        for y in range(mask.height):
            _, _, _, mask_alpha = mask.getpixel((x, y))
            src_x, src_y = x - img_x, y - img_y

            if 0 <= src_x < image.width and 0 <= src_y < image.height:
                r, g, b, img_alpha = image.getpixel((src_x, src_y))
                combined_alpha = int(mask_alpha * img_alpha / 255)
                masked_result.putpixel((x, y), (r, g, b, combined_alpha))
            else:
                masked_result.putpixel((x, y), (0, 0, 0, 0))

    result = Image.new('RGBA', size, (0, 0, 0, 0))
    position = (
        (size[0] - mask.width) // 2,
        (size[1] - mask.height) // 2
    )

    result.alpha_composite(masked_result, position)

    png_info = PngImagePlugin.PngInfo()
    png_info.add(b"gAMA", struct.pack(">I", 45455))
    png_info.add(b"sRGB", struct.pack("B", 0))

    if final_size is not None:
        result = result.resize(final_size, Image.Resampling.LANCZOS)

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    result.save(output_path, pnginfo=png_info, dpi=(72, 72))

    print(f"Masked image saved as {output_path}")
    print("")


def generate(entries: list[dict], dest: str) -> None:
    print("Generating textures...")
    print("")

    total = sum(1 for e in entries if not e["copy"] for r in RESOURCE_TYPES if r in e["config"])
    generated = 0

    for entry in entries:
        if entry["copy"]: continue

        agent = entry["agent"]
        skin = entry["skin"]
        index = entry["index"]
        variant = entry["variant"]
        source = entry["source"]
        config = entry["config"]

        skin_suffix = "" if index == 0 else skin
        filename = f"{agent}{skin_suffix}{variant}"

        for resource_type in RESOURCE_TYPES:
            # not recommended but someone could totally do this if they wanted
            if resource_type not in config: continue

            generated += 1

            info = RESOURCE_INFO[resource_type]
            settings = config[resource_type]
            offset = settings.get("offset", (0, 0))
            scale = settings.get("scale", 0.7)
            rotation = settings.get("rotation", 0)

            output_path = os.path.join(
                dest, MOD_NAME, resource_type, f"{filename}.png"
            )

            print(
                f"[{agent}/{skin}/{variant}] ({generated}/{total}) Generating "
                f"image resource '{resource_type}' "
                "({ "
                f"offset: {offset}, "
                f"scale: {scale}, "
                f"rotation: {rotation} "
                "})"
            )

            apply_mask(
                size=info["size"],
                mask_path=f"masks/{resource_type}.png",
                image_path=source,
                output_path=output_path,
                image_offset=offset,
                image_scale=scale,
                image_rotation=rotation,
                final_size=info["final_size"]
            )
