import os
from PIL import Image


class Dataset_Inspector_Class:
    """Inspects resolution statistics across a directory of CT images or masks."""

    IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff")

    def __init__(self, image_dir):
        self.image_dir = os.path.abspath(os.path.expanduser(image_dir))

    def inspect(self):
        if not os.path.isdir(self.image_dir):
            raise FileNotFoundError(f"Directory not found: {self.image_dir}")

        heights, widths = [], []
        for fname in sorted(os.listdir(self.image_dir)):
            if fname.startswith(".") or not fname.lower().endswith(self.IMAGE_EXTENSIONS):
                continue
            with Image.open(os.path.join(self.image_dir, fname)) as img:
                w, h = img.size
                widths.append(w)
                heights.append(h)

        if not heights:
            print(f"[CT-Hemo-Mask2YOLO] No images found in {self.image_dir}")
            return {}

        stats = {
            "count": len(heights),
            "avg_height": sum(heights) / len(heights),
            "avg_width": sum(widths) / len(widths),
            "min_height": min(heights),
            "max_height": max(heights),
            "min_width": min(widths),
            "max_width": max(widths),
        }
        print(
            f"[CT-Hemo-Mask2YOLO] {stats['count']} images | "
            f"mean={stats['avg_width']:.1f}x{stats['avg_height']:.1f} | "
            f"range={stats['min_width']}x{stats['min_height']}..{stats['max_width']}x{stats['max_height']}"
        )
        return stats
