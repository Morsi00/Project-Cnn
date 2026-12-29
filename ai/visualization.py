"""Danger status, colors and drawing of the report image. The live screen is drawn by results.js."""
from PIL import Image, ImageColor, ImageDraw, ImageFont

import config


def get_status(class_name, detector_label=None, review=None):
    """The more dangerous of the two models wins. An employee review overrides both.
    Returns None for a rejected detection."""
    action = (review or {}).get("action")
    if action == "reject":
        return None
    if action == "correct":
        names = [review["class_name"]]
    else:
        names = [n for n in (class_name, detector_label) if n]
    return max((config.STATUS.get(n, "Suspicious") for n in names), key=config.STATUS_LEVELS.index)


def get_color(status):
    return ImageColor.getrgb(config.COLORS[status])


def apply_reviews(objects, reviews=None):
    """Objects as the employee sees them: rejected removed, corrected classes and statuses updated."""
    result = []
    for obj in objects:
        review = (reviews or {}).get(str(obj["object_id"]))
        status = get_status(obj["class_name"], obj.get("detector_label"), review)
        if status is None:
            continue
        item = {**obj, "status": status}
        if review and review.get("action") == "correct":
            item.update(class_name=review["class_name"], confidence=None)
        result.append(item)
    return result


def line_width(image):
    return max(2, round(max(image.size) / 400))


def draw_masks(image, objects, alpha=0.3):
    layer = Image.new("RGBA", image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    for obj in objects:
        if len(obj["mask"]) >= 3:
            draw.polygon([tuple(p) for p in obj["mask"]], fill=get_color(obj["status"]) + (int(255 * alpha),))
    return Image.alpha_composite(image.convert("RGBA"), layer).convert("RGB")


def draw_boxes(image, objects):
    result = image.copy()
    draw = ImageDraw.Draw(result)
    for obj in objects:
        draw.rectangle(obj["bbox"], outline=get_color(obj["status"]), width=line_width(image))
    return result


def draw_labels(image, objects):
    """Name and confidence on a dark tag, kept inside the image."""
    result = image.copy()
    draw = ImageDraw.Draw(result)
    font = ImageFont.load_default(size=max(12, image.width // 60))
    for obj in objects:
        confidence = obj.get("confidence")
        text = f"{obj['class_name']} {'(corrected)' if confidence is None else f'{confidence:.1%}'}"
        left, top, right, bottom = draw.textbbox((0, 0), text, font=font)
        w, h = right - left + 8, bottom - top + 8
        x1, y1 = obj["bbox"][0], obj["bbox"][1]
        x = max(0, min(x1, image.width - w))
        y = y1 - h if y1 >= h else min(y1, image.height - h)
        draw.rectangle((x, y, x + w, y + h), fill=(11, 19, 38))
        draw.text((x + 4 - left, y + 4 - top), text, font=font, fill=get_color(obj["status"]))
    return result


def highlight_object(image, objects, object_id):
    """Dim everything except the selected object and draw a thick box around it."""
    selected = next((o for o in objects if o["object_id"] == object_id), None)
    if selected is None:
        return image.copy()
    result = Image.blend(image, Image.new("RGB", image.size), 0.45)
    result.paste(image.crop(tuple(selected["bbox"])), tuple(selected["bbox"][:2]))
    ImageDraw.Draw(result).rectangle(selected["bbox"], outline=get_color(selected["status"]),
                                     width=line_width(image) * 2)
    return result


def render_result(image, objects, reviews=None, selected_id=None):
    """Final image for saving or the report."""
    shown = apply_reviews(objects, reviews)
    result = draw_masks(image.convert("RGB"), shown)
    if selected_id is not None:
        result = highlight_object(result, shown, selected_id)
    return draw_labels(draw_boxes(result, shown), shown)
