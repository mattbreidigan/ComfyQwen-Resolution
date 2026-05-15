import math
from typing import List, Tuple

import torch

# ComfyUI core imports
try:
    from comfy.comfy_types import IO
except Exception:
    # Fallback for older versions where IO may not exist; use string types
    class IO:
        IMAGE = "IMAGE"
        INT = "INT"


class NearestQwenResolution:
    """Returns the recommended Qwen-Image resolution nearest to the input image.

    - Input: IMAGE tensor shaped (B, H, W, C)
    - Output: width(INT), height(INT) of the closest Qwen-Image preset by aspect ratio,
      resolving ties by smallest size delta to the input dimensions.
    """

    # Recommended Qwen-Image presets (from Qwen Image Size Picker)
    # Keep orientation labels to filter by input orientation.
    QWEN_PRESETS: List[Tuple[int, int, str]] = [
        # Vertical
        (928, 1664, "Vertical"),   # 9:16
        (1056, 1584, "Vertical"),  # 2:3
        (1140, 1472, "Vertical"),  # 3:4
        # Square
        (1328, 1328, "Square"),    # 1:1
        # Horizontal
        (1664, 928, "Wide"),       # 16:9
        (1584, 1056, "Wide"),      # 3:2
        (1472, 1140, "Wide"),      # 4:3
    ]

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "image": (IO.IMAGE, {"tooltip": "Input image tensor (B,H,W,C)."}),
                "square_tolerance": (IO.INT, {"default": 3, "min": 0, "max": 20, "step": 1, "display": "number", "tooltip": "Percent within which AR is treated as square."}),
            }
        }

    RETURN_TYPES = (IO.INT, IO.INT)
    RETURN_NAMES = ("width", "height")
    FUNCTION = "nearest"
    CATEGORY = "image/resolution"

    @staticmethod
    def _orientation_from_dims(w: int, h: int, tol_percent: float = 3.0) -> str:
        """Classify orientation based on dimensions with tolerance for square.
        tol_percent: percent difference threshold to consider square.
        """
        if w == h:
            return "Square"
        # Relative difference
        diff = abs(w - h) / max(w, h) * 100.0
        if diff <= tol_percent:
            return "Square"
        return "Wide" if w > h else "Vertical"

    @staticmethod
    def _score(ar_in: float, w_in: int, h_in: int, w_p: int, h_p: int) -> Tuple[float, int]:
        """Compute (ratio_delta, size_delta) for tie-breaking.
        - ratio_delta: absolute difference in aspect ratios
        - size_delta: sum of absolute deltas in width and height
        """
        ar_p = w_p / h_p
        ratio_delta = abs(ar_in - ar_p)
        size_delta = abs(w_in - w_p) + abs(h_in - h_p)
        return (ratio_delta, size_delta)

    def nearest(self, image: torch.Tensor, square_tolerance: int = 3) -> Tuple[int, int]:
        if image is None or not isinstance(image, torch.Tensor):
            raise ValueError("image input must be a torch.Tensor")
        if image.ndim < 3:
            raise ValueError("image tensor must have at least 3 dims (H,W,...) or 4 dims (B,H,W,C)")

        # Support batches by using the first frame's dimensions
        if image.ndim >= 3:
            h = int(image.shape[1])
            w = int(image.shape[2])
        else:
            raise ValueError("Unsupported image tensor shape")

        ar_in = w / h if h != 0 else 1.0
        orientation = self._orientation_from_dims(w, h, float(square_tolerance))

        # Filter presets by orientation, allow Square always as candidate if input is Square
        presets = [p for p in self.QWEN_PRESETS if p[2] == orientation]
        if orientation == "Square":
            presets = [p for p in self.QWEN_PRESETS if p[2] == "Square"]

        # Safety: if no presets found (shouldn't happen), fallback to all
        if not presets:
            presets = self.QWEN_PRESETS[:]

        # Choose preset with smallest ratio_delta, then smallest size_delta
        best = None
        best_score = (math.inf, math.inf)
        for w_p, h_p, _ in presets:
            score = self._score(ar_in, w, h, w_p, h_p)
            if score < best_score:
                best_score = score
                best = (w_p, h_p)

        # As a final tie-break, if still None, return square preset
        if best is None:
            best = (1328, 1328)
        return best


NODE_CLASS_MAPPINGS = {
    "NearestQwenResolution": NearestQwenResolution,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "NearestQwenResolution": "📐 Nearest Qwen Resolution",
}
