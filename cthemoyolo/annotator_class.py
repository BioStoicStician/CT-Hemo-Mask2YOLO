import os
import numpy as np
from PIL import Image


class Mask_To_YOLO_Annotator_Class:
    """Converts binary CT hemorrhage segmentation masks (.png/.jpg) into normalized YOLO .txt bounding boxes."""

    IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff")

    def __init__(self, mask_dir_local, output_dir_local, class_label_local, threshold=128):
        self.mask_dir = os.path.abspath(os.path.expanduser(mask_dir_local))
        self.output_dir = os.path.abspath(os.path.expanduser(output_dir_local))
        self.class_label = int(class_label_local)
        self.threshold = int(threshold)

    @staticmethod
    def mask_to_bboxes(mask_array, threshold=128):
        """Extract [x1, y1, x2, y2] bounding boxes for each connected lesion region."""
        binary = (mask_array >= threshold).astype(np.uint8)
        if not np.any(binary):
            return []

        try:
            from skimage.measure import label, regionprops
            lbl = label(binary, connectivity=2)
            bboxes = []
            for prop in regionprops(lbl):
                y1, x1, y2, x2 = prop.bbox
                bboxes.append([x1, y1, x2, y2])
            return bboxes
        except ImportError:
            # Pure NumPy/SciPy fallback if scikit-image is not installed
            from scipy import ndimage
            lbl, num = ndimage.label(binary)
            bboxes = []
            for sl in ndimage.find_objects(lbl):
                if sl is None:
                    continue
                y_slice, x_slice = sl
                bboxes.append([x_slice.start, y_slice.start, x_slice.stop, y_slice.stop])
            return bboxes

    @staticmethod
    def bbox_to_yolo_line(class_label, bbox, img_width, img_height):
        x1, y1, x2, y2 = bbox
        x_center = ((x1 + x2) / 2.0) / float(img_width)
        y_center = ((y1 + y2) / 2.0) / float(img_height)
        box_w = abs(x2 - x1) / float(img_width)
        box_h = abs(y2 - y1) / float(img_height)
        return f"{class_label} {x_center:.6f} {y_center:.6f} {box_w:.6f} {box_h:.6f}"

    def convert_single_mask(self, mask_path):
        mask_arr = np.array(Image.open(mask_path).convert("L"))
        img_height, img_width = mask_arr.shape[:2]
        bboxes = self.mask_to_bboxes(mask_arr, threshold=self.threshold)

        lines = [
            self.bbox_to_yolo_line(self.class_label, b, img_width, img_height)
            for b in bboxes
        ]
        stem = os.path.splitext(os.path.basename(mask_path))[0]
        save_path = os.path.join(self.output_dir, f"{stem}.txt")
        with open(save_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + ("\n" if lines else ""))
        return save_path, len(lines)

    def make_dir(self):
        if not os.path.isdir(self.mask_dir):
            raise FileNotFoundError(f"Mask directory not found: {self.mask_dir}")
        os.makedirs(self.output_dir, exist_ok=True)

        mask_files = sorted(
            f for f in os.listdir(self.mask_dir)
            if not f.startswith(".")
            and f.lower().endswith(self.IMAGE_EXTENSIONS)
        )

        total_boxes = 0
        non_empty = 0
        for fname in mask_files:
            _, n_boxes = self.convert_single_mask(os.path.join(self.mask_dir, fname))
            total_boxes += n_boxes
            if n_boxes > 0:
                non_empty += 1

        print(
            f"[CT-Hemo-Mask2YOLO] Processed {len(mask_files)} mask(s): "
            f"{non_empty} with lesions ({total_boxes} YOLO boxes) -> {self.output_dir}"
        )
        return {"files": len(mask_files), "non_empty": non_empty, "boxes": total_boxes}
