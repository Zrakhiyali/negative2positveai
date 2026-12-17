from typing import Optional

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.concurrency import run_in_threadpool
from fastapi.middleware.cors import CORSMiddleware

from PIL import Image, UnidentifiedImageError

from io import BytesIO
import numpy as np
import base64

from processor import process_image
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://YOUR-VERCEL-DOMAIN.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================
# 1. CREATE FASTAPI APP
# ============================================================

app = FastAPI(
    title="FilmRestore AI API",
    description="Film Negative Restoration Service",
    version="1.1.0"
)


# ============================================================
# 2. CORS SETTINGS
# ============================================================

app.add_middleware(
    CORSMiddleware,
    # any port on localhost / 127.0.0.1 (5173, 5174, 5175, 5177, 3000, ...)
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Largest side (pixels) of the image that is processed.
# Bigger images are shrunk first: much faster, far less RAM,
# and the Base64 response stays small enough for the browser.
MAX_SIDE = 2000


# ============================================================
# 3. CONVERT NUMPY IMAGE TO BASE64
# ============================================================

def image_to_base64(image):

    buffer = BytesIO()

    Image.fromarray(image).save(
        buffer,
        format="PNG"
    )

    encoded = base64.b64encode(
        buffer.getvalue()
    ).decode("utf-8")

    return f"data:image/png;base64,{encoded}"


# ============================================================
# 4. HOME ENDPOINT
# ============================================================

@app.get("/")
def home():

    return {
        "message": "FilmRestore AI API is running",
        "status": "online"
    }


# ============================================================
# 5. IMAGE PROCESSING ENDPOINT
# ============================================================

@app.post("/process")
async def process_uploaded_image(
    file: UploadFile = File(...),
    color_method: str = "Percentile",
    low_percentile: float = 1,
    high_percentile: float = 99,
    kernel_size: int = 5,
    sigma: float = 1.0,

    # --- new optional settings (blue tint removal) ---
    invert: bool = True,
    neutral_x: Optional[int] = None,   # x (column) of a white / gray pixel
    neutral_y: Optional[int] = None,   # y (row) of a white / gray pixel
    gain_r: float = 1.0,
    gain_g: float = 1.0,
    gain_b: float = 1.0,
):

    # Validate file type

    if file.content_type not in [
        "image/jpeg",
        "image/png",
        "image/webp"
    ]:

        raise HTTPException(
            status_code=400,
            detail="Unsupported image format."
        )

    # Validate settings

    if color_method not in ["Percentile", "Gray World"]:

        raise HTTPException(
            status_code=400,
            detail="Invalid color correction method."
        )

    if not (
        0 <= low_percentile < high_percentile <= 100
    ):

        raise HTTPException(
            status_code=400,
            detail="Invalid percentile settings."
        )

    if kernel_size < 3 or kernel_size > 31 or kernel_size % 2 == 0:

        raise HTTPException(
            status_code=400,
            detail="Kernel size must be an odd number between 3 and 31."
        )

    if not np.isfinite(sigma) or sigma <= 0 or sigma > 20:

        raise HTTPException(
            status_code=400,
            detail="Sigma must be between 0 and 20."
        )

    if (neutral_x is None) != (neutral_y is None):

        raise HTTPException(
            status_code=400,
            detail="neutral_x and neutral_y must be sent together."
        )

    for gain in (gain_r, gain_g, gain_b):

        if not np.isfinite(gain) or gain < 0.3 or gain > 3:

            raise HTTPException(
                status_code=400,
                detail="Gains must be between 0.3 and 3."
            )

    try:

        contents = await file.read()

        if len(contents) > 15 * 1024 * 1024:

            raise HTTPException(
                status_code=413,
                detail="Image size must not exceed 15 MB."
            )

        original = Image.open(
            BytesIO(contents)
        ).convert("RGB")

        original_image = np.array(
            original,
            dtype=np.uint8
        )

    except HTTPException:

        raise

    except (UnidentifiedImageError, OSError):

        raise HTTPException(
            status_code=400,
            detail="Could not read the uploaded image."
        )

    # Neutral point must be inside the ORIGINAL image

    orig_height, orig_width = original_image.shape[:2]

    neutral_point = None

    if neutral_x is not None:

        if not (0 <= neutral_x < orig_width and 0 <= neutral_y < orig_height):

            raise HTTPException(
                status_code=400,
                detail="Neutral point is outside the image."
            )

        neutral_point = (neutral_x, neutral_y)

    # Shrink very large images (and move the neutral point with them)

    longest = max(orig_width, orig_height)

    if longest > MAX_SIDE:

        scale = MAX_SIDE / longest

        new_size = (
            max(1, round(orig_width * scale)),
            max(1, round(orig_height * scale))
        )

        original_image = np.array(
            Image.fromarray(original_image).resize(new_size, Image.LANCZOS),
            dtype=np.uint8
        )

        if neutral_point is not None:

            neutral_point = (
                min(round(neutral_point[0] * scale), new_size[0] - 1),
                min(round(neutral_point[1] * scale), new_size[1] - 1)
            )

    height, width = original_image.shape[:2]

    try:

        # Run the processing pipeline in a worker thread
        # (so the server stays responsive during heavy work)

        results = await run_in_threadpool(
            process_image,
            original_image,
            invert=invert,
            color_method=color_method,
            low_percentile=low_percentile,
            high_percentile=high_percentile,
            neutral_point=neutral_point,
            gains=(gain_r, gain_g, gain_b),
            kernel_size=kernel_size,
            sigma=sigma
        )

        # Convert results to Base64

        response = {

            "success": True,

            "image_size": {
                "width": width,
                "height": height
            },

            "original_size": {
                "width": orig_width,
                "height": orig_height
            },

            "results": {

                "positive": image_to_base64(
                    results["positive"]
                ),

                "corrected": image_to_base64(
                    results["corrected"]
                ),

                "gaussian": image_to_base64(
                    results["gaussian"]
                ),

                "histogram": image_to_base64(
                    results["histogram"]
                )

            }

        }

        return response

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Image processing failed: {str(error)}"
        )
