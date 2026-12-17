"""
processor.py  -  Film negative restoration

Used by main.py (FastAPI):
    from processor import process_image

Input images are RGB uint8 numpy arrays (PIL -> np.array).
Requirements: numpy, opencv-python-headless
"""

import cv2
import numpy as np


# ============================================================
# 1. REMOVE ORANGE MASK (optional, for real color negatives)
# ============================================================

def remove_orange_mask(negative, base_color):
    """
    base_color = (R, G, B) average color of the unexposed film base
    (the clear orange area between frames). Each channel is divided
    by it BEFORE inverting the negative.
    """

    neg = negative.astype(np.float32)

    base = np.array(base_color, dtype=np.float32)

    neg = neg / (base + 1e-8) * 255

    return np.clip(neg, 0, 255).astype(np.uint8)


# ============================================================
# 2. NEGATIVE TO POSITIVE
# ============================================================

def negative_to_positive(image):

    positive = 255 - image

    return positive.astype(np.uint8)


# ============================================================
# 3. COLOR CORRECTION (per-channel black / white points)
# ============================================================

def color_correction(
    image,
    method="Percentile",
    low_percentile=1,
    high_percentile=99
):

    image = image.astype(np.float32)

    if method == "Percentile":

        corrected = np.zeros_like(image)

        for channel in range(3):

            channel_data = image[:, :, channel]

            low = np.percentile(channel_data, low_percentile)
            high = np.percentile(channel_data, high_percentile)

            if high > low:

                corrected[:, :, channel] = (
                    (channel_data - low) /
                    (high - low) * 255
                )

            else:

                corrected[:, :, channel] = channel_data

        return np.clip(corrected, 0, 255).astype(np.uint8)

    elif method == "Gray World":

        channel_means = np.mean(image, axis=(0, 1))

        gray_mean = np.mean(channel_means)

        corrected = image * (gray_mean / (channel_means + 1e-8))

        return np.clip(corrected, 0, 255).astype(np.uint8)

    else:

        raise ValueError("Unknown color correction method")


# ============================================================
# 4. NEUTRAL BALANCE (removes the blue tint in the mid-tones)
# ============================================================

def neutral_balance(image, point, patch=15):
    """
    point = (x, y) a pixel that should be WHITE / GRAY in the real
    scene (wall, cloud, white shirt...). x = column, y = row.

    A per-channel gamma is computed so that this reference becomes
    neutral. Black (0) and white (255) are not changed, so the
    black / white points from color_correction stay intact.
    """

    x, y = point

    r = patch // 2

    y0, y1 = max(y - r, 0), y + r + 1
    x0, x1 = max(x - r, 0), x + r + 1

    ref = image[y0:y1, x0:x1].reshape(-1, 3).astype(np.float32).mean(axis=0) / 255

    ref = np.clip(ref, 0.05, 0.95)

    gamma = np.log(ref.mean()) / np.log(ref)

    out = (image.astype(np.float32) / 255) ** gamma

    return np.clip(out * 255, 0, 255).astype(np.uint8)


def apply_gains(image, gains):
    """Manual per-channel multipliers (R, G, B).
    Example: (1.0, 1.0, 0.9) reduces blue by 10 percent."""

    out = image.astype(np.float32) * np.array(gains, dtype=np.float32)

    return np.clip(out, 0, 255).astype(np.uint8)


# ============================================================
# 5. GAUSSIAN KERNEL
# ============================================================

def gaussian_kernel(size=5, sigma=1.0):

    center = size // 2

    x, y = np.mgrid[
        -center:center + 1,
        -center:center + 1
    ]

    kernel = np.exp(-(x**2 + y**2) / (2 * sigma**2))

    kernel = kernel / np.sum(kernel)

    return kernel.astype(np.float32)


# ============================================================
# 6. CUSTOM CONVOLUTION
# ============================================================

def convolution_numpy(image, kernel):

    image = image.astype(np.float32)

    is_gray = image.ndim == 2

    if is_gray:

        image = image[:, :, np.newaxis]

    h, w, channels = image.shape

    kh, kw = kernel.shape

    pad_h = kh // 2
    pad_w = kw // 2

    padded = np.pad(
        image,
        (
            (pad_h, pad_h),
            (pad_w, pad_w),
            (0, 0)
        ),
        mode="reflect"
    )

    output = np.zeros_like(image)

    for i in range(kh):

        for j in range(kw):

            output += kernel[i, j] * padded[i:i + h, j:j + w, :]

    output = np.clip(output, 0, 255)

    output = output.astype(np.uint8)

    if is_gray:

        output = output[:, :, 0]

    return output


# ============================================================
# 7. GAUSSIAN FILTER
# ============================================================

def gaussian_filter_numpy(image, kernel_size=5, sigma=1.0):

    kernel = gaussian_kernel(size=kernel_size, sigma=sigma)

    return convolution_numpy(image, kernel)


# ============================================================
# 8. HISTOGRAM EQUALIZATION
# ============================================================

def histogram_equalization_numpy(gray):

    histogram = np.bincount(gray.ravel(), minlength=256)

    probabilities = histogram / gray.size

    cdf = np.cumsum(probabilities)

    nonzero_cdf = cdf[cdf > 0]

    cdf_min = nonzero_cdf[0]

    if cdf_min >= 1:

        return gray.copy()

    mapping = (cdf - cdf_min) / (1 - cdf_min) * 255

    mapping = np.clip(mapping, 0, 255).astype(np.uint8)

    return mapping[gray]


# ============================================================
# 9. CONTRAST ENHANCEMENT (on L channel only)
# ============================================================

def enhance_contrast(image):

    lab = cv2.cvtColor(image, cv2.COLOR_RGB2LAB)

    L, A, B = cv2.split(lab)

    L_equalized = histogram_equalization_numpy(L)

    lab_equalized = cv2.merge([L_equalized, A, B])

    return cv2.cvtColor(lab_equalized, cv2.COLOR_LAB2RGB)


# ============================================================
# 10. COMPLETE RESTORATION PIPELINE
# ============================================================

def process_image(
    original_image,            # RGB uint8
    invert=True,               # False if the input is already positive
    film_base_color=None,      # (R, G, B) of unexposed film, optional
    color_method="Percentile",
    low_percentile=1,
    high_percentile=99,
    neutral_point=None,        # (x, y) of something white / gray, optional
    gains=(1.0, 1.0, 1.0),     # manual (R, G, B) multipliers
    kernel_size=5,
    sigma=1.0
):

    image = original_image

    # Optional: remove the orange mask BEFORE inverting a real negative

    if invert and film_base_color is not None:

        image = remove_orange_mask(image, film_base_color)

    # Negative -> positive

    positive = negative_to_positive(image) if invert else image.copy()

    # Black / white points per channel

    corrected = color_correction(
        positive,
        method=color_method,
        low_percentile=low_percentile,
        high_percentile=high_percentile
    )

    # Mid-tone balance: removes the blue tint

    if neutral_point is not None:

        corrected = neutral_balance(corrected, neutral_point)

    corrected = apply_gains(corrected, gains)

    # Gaussian filter (denoise)

    gaussian = gaussian_filter_numpy(
        corrected,
        kernel_size=kernel_size,
        sigma=sigma
    )

    # Histogram equalization on the denoised image (final result)

    final = enhance_contrast(gaussian)

    return {
        "positive": positive,
        "corrected": corrected,
        "gaussian": gaussian,
        "histogram": final
    }
