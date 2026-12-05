from PIL import Image


ALLOWED_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".bmp",
    ".webp"
}


def validate_image(image_path):

    try:

        image = Image.open(image_path)

        image.verify()

        return {
            "valid": True
        }

    except Exception as error:

        return {
            "valid": False,
            "error": f"Invalid image: {error}"
        }


def load_image(image_path):

    image = Image.open(image_path)

    image = image.convert("RGB")

    return image

# Foreground evidence for single vegetables photographed on a contrasting
# background. Does not change the model's input tensor or its class scores.
from collections import deque
import numpy as np
from PIL import ImageFilter


def _morph(mask, operation):
    image = Image.fromarray(mask.astype(np.uint8) * 255)
    return np.asarray(image.filter(operation(3))) > 0


def _components(mask):
    """Yield connected pixel coordinates using eight-neighbour connectivity."""
    remaining = mask.copy()
    height, width = remaining.shape
    for y, x in np.argwhere(remaining):
        if not remaining[y, x]:
            continue
        remaining[y, x] = False
        queue = deque([(int(y), int(x))])
        points = []
        while queue:
            y0, x0 = queue.popleft()
            points.append((y0, x0))
            for dy, dx in ((-1,-1), (-1,0), (-1,1), (0,-1),
                           (0,1), (1,-1), (1,0), (1,1)):
                yy, xx = y0 + dy, x0 + dx
                if 0 <= yy < height and 0 <= xx < width and remaining[yy, xx]:
                    remaining[yy, xx] = False
                    queue.append((yy, xx))
        yield np.array(points, dtype=np.int32)


def _object_component(mask):
    """Reject frame-like components rather than blindly keeping the largest."""
    height, width = mask.shape
    minimum = max(8, int(mask.size * 0.002))
    best_score = 0.0
    best = np.zeros_like(mask, dtype=bool)
    for points in _components(mask):
        area = len(points)
        if area < minimum or area > mask.size * 0.75:
            continue
        y, x = points.T
        edge_count = ((y == 0) | (y == height - 1) |
                      (x == 0) | (x == width - 1)).sum()
        edges = sum((bool((y == 0).any()), bool((y == height - 1).any()),
                     bool((x == 0).any()), bool((x == width - 1).any())))
        # A close-up vegetable may touch two or three sides. Reject only
        # components that actually hug the frame, not all clipped objects.
        margin = max(2, int(min(height, width) * 0.12))
        near_frame = ((y < margin) | (y >= height - margin) |
                      (x < margin) | (x >= width - margin))
        perimeter_fraction = edge_count / max(1, 2 * (height + width) - 4)
        if edge_count and near_frame.mean() > 0.78:
            continue
        if edges == 4 and (perimeter_fraction > 0.55 or area > mask.size * 0.5):
            continue
        score = area * (1 - 0.5 * perimeter_fraction)
        if score > best_score:
            best_score = score
            best[:] = False
            best[y, x] = True
    return best


def _fill_holes(mask):
    result = mask.copy()
    height, width = mask.shape
    for points in _components(~mask):
        y, x = points.T
        if not ((y == 0) | (y == height - 1) |
                (x == 0) | (x == width - 1)).any():
            # Only fill small internal gaps, not large true openings.
            if len(points) <= max(8, int(mask.sum() * 0.15)):
                result[y, x] = True
    return result


def _image_evidence(image, size):
    """Separate foreground colours from the palette sampled at image edges."""
    width, height = size
    rgb = np.asarray(image.convert("RGB").resize(size, Image.Resampling.BILINEAR),
                     dtype=np.float32)
    edge = np.zeros((height, width), dtype=bool)
    edge[[0, -1], :] = True
    edge[:, [0, -1]] = True
    # RGB differences distinguish a vegetable from light and dark neutral
    # backgrounds, without turning an entire black border into foreground.
    chroma = np.stack((rgb[:, :, 0] - rgb[:, :, 1],
                       rgb[:, :, 1] - rgb[:, :, 2]), axis=-1)
    samples = chroma[edge]
    # A cropped object can itself occupy many border pixels. If a sizeable
    # neutral border remains, build the background palette only from those
    # neutral pixels, so orange/green/red object colours are not mistaken
    # for background. The test is class-independent.
    border_rgb = rgb[edge]
    neutral = np.ptp(border_rgb, axis=-1) <= 40
    if neutral.mean() >= 0.35:
        samples = samples[neutral]
    # Quantised palette ignores isolated border pixels/noise.
    bins = np.round(samples / 10).astype(np.int32)
    _, inverse, counts = np.unique(bins, axis=0, return_inverse=True,
                                    return_counts=True)
    distance = np.full((height, width), np.inf, dtype=np.float32)
    palette_indices = np.flatnonzero(counts >= max(3, int(len(samples) * 0.025)))
    if not len(palette_indices):
        return np.zeros((height, width), dtype=bool)
    for k in palette_indices:
        centre = np.median(samples[inverse == k], axis=0)
        distance = np.minimum(distance, np.linalg.norm(chroma - centre, axis=-1))
    colour = (distance > 16) & (rgb.max(axis=-1) > 22)
    colour = _morph(_morph(colour, ImageFilter.MaxFilter), ImageFilter.MinFilter)
    colour = _fill_holes(_object_component(colour))
    if colour.any():
        # Grow strong colour seeds into nearby lower-contrast object pixels.
        weak = (distance > 8) & (rgb.max(axis=-1) > 18)
        weak = _morph(_morph(weak, ImageFilter.MaxFilter), ImageFilter.MinFilter)
        grown = colour.copy()
        for _ in range(max(width, height)):
            updated = grown | (_morph(grown, ImageFilter.MaxFilter) & weak)
            if np.array_equal(updated, grown):
                break
            grown = updated
        # Avoid an expanded region that spills into the image frame.
        candidate = _fill_holes(_object_component(grown))
        if candidate.sum() >= colour.sum() and candidate.sum() <= colour.sum() * 3:
            return candidate
        return colour
    # Achromatic vegetables may still contrast in brightness with a plain
    # background. Use this only with a fairly uniform border.
    grey = rgb.mean(axis=-1)
    border_grey = grey[edge]
    if np.percentile(border_grey, 90) - np.percentile(border_grey, 10) < 45:
        intensity = np.abs(grey - np.median(border_grey)) > 32
        intensity = _morph(_morph(intensity, ImageFilter.MaxFilter), ImageFilter.MinFilter)
        return _fill_holes(_object_component(intensity))
    return np.zeros((height, width), dtype=bool)


def refine_segmentation(image, probability):
    """Return (0/1 mask, method, status); no class-specific hard-coded shape.

    Compare both polarities of the learned mask with foreground evidence.
    When the model cannot localize the vegetable, report the image-based
    fallback explicitly. An uncertain result must not be called a reliable
    neural segmentation.
    """
    probability = np.asarray(probability, dtype=np.float32)
    if probability.ndim != 2 or not np.isfinite(probability).all():
        raise ValueError("Expected a finite 2-D segmentation probability map")
    height, width = probability.shape
    if min(height, width) < 3:
        raise ValueError("Segmentation map is too small")
    evidence = _image_evidence(image, (width, height))
    candidates = [_object_component(probability >= 0.5),
                  _object_component(probability < 0.5)]

    if evidence.sum() >= max(8, int(evidence.size * 0.005)):
        def iou(candidate):
            union = (candidate | evidence).sum()
            return float((candidate & evidence).sum() / union) if union else 0.0
        best = max(candidates, key=iou)
        if iou(best) >= 0.55:
            # Allow model-supported boundaries within one pixel of the
            # image foreground; cannot reintroduce remote black borders.
            nearby = _morph(evidence, ImageFilter.MaxFilter)
            mask = _fill_holes(_object_component(evidence | (best & nearby)))
            return mask.astype(np.uint8), "model_image_refined", "estimated"
        return evidence.astype(np.uint8), "image_evidence_fallback", "estimated"

    # No independent evidence: avoid inventing a confident mask.
    best = max(candidates, key=lambda mask: int(mask.sum()))
    return best.astype(np.uint8), "model_only_unverified", "uncertain"
