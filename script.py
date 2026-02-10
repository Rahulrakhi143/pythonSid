from PIL import Image, ImageDraw, ImageFont
from rembg import remove

# -------------------
# USER INPUT
# -------------------
a = "rahul"
text = a


# -------------------
# AUTO PASSPORT CROP
# -------------------
def crop_to_passport_if_needed(img):
    width, height = img.size
    ratio = width / height
    passport_ratio = 2 / 3

    # If already near passport ratio, return as is
    if abs(ratio - passport_ratio) < 0.05:
        return img

    # Crop upper body area
    new_height = int(height * 0.6)
    top = int(height * 0.05)
    bottom = top + new_height

    cropped = img.crop((0, top, width, bottom))

    # Center crop width to 2:3
    new_width = int((2 / 3) * new_height)
    left = (width - new_width) // 2
    right = left + new_width

    return cropped.crop((left, 0, right, new_height))


# -------------------
# MAIN FUNCTION
# -------------------
def image_shape_with_ram_ram_and_photo(input_image_path, output_image_path):
    # Load image
    img = Image.open(input_image_path).convert("RGBA")
    img = crop_to_passport_if_needed(img)

    # Remove background
    img_no_bg = remove(img)

    width, height = img_no_bg.size

    # -----------------------------
    # BLACK & WHITE + BLUE TONE
    # -----------------------------
    gray = img_no_bg.convert("L")

    blue_img = Image.merge(
        "RGBA",
        (
            gray.point(lambda p: int(p * 0.4)),   # R
            gray.point(lambda p: int(p * 0.6)),   # G
            gray.point(lambda p: int(p * 1.2)),   # B
            img_no_bg.split()[-1]                 # Alpha
        )
    )

    # Reduce opacity
    r, g, b, alpha = blue_img.split()
    alpha = alpha.point(lambda p: int(p * 0.70))
    img_no_bg = Image.merge("RGBA", (r, g, b, alpha))

    # -----------------------------
    # LINEAR DENSE WATERMARK
    # -----------------------------
    text_img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(text_img)

    try:
        font = ImageFont.truetype("arial.ttf", 18)  # BIG TEXT
    except:
        font = ImageFont.load_default()

    text_color = (0, 0, 0, 120)  # semi-transparent black

    bbox = draw.textbbox((0, 0), text, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]

    y = 0
    while y < height:
        x = 0
        while x < width:
            draw.text((x, y), text, fill=text_color, font=font)
            x += int(text_w * 1.1)
        y += int(text_h * 1.1)

    # -----------------------------
    # MASK & COMBINE
    # -----------------------------
    alpha_mask = img_no_bg.split()[-1]

    photo_inside = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    photo_inside.paste(img_no_bg, (0, 0), mask=alpha_mask)

    text_inside = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    text_inside.paste(text_img, (0, 0), mask=alpha_mask)

    final_img = Image.alpha_composite(photo_inside, text_inside)

    # Save output
    final_img.save(output_image_path, "PNG")
    print("✅ Output image saved at:", output_image_path)


# -------------------
# USAGE
# -------------------
image_shape_with_ram_ram_and_photo(
    input_image_path=r"F:\Henupscomplete\Henu\input.jpeg",
    output_image_path=r"F:\Henupscomplete\Henu\output_ram_ram_passport_linear_dense_bw_blue.png"
)
