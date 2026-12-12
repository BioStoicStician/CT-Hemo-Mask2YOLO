import os
import shutil
import pandas as pd


class CT_Cohort_Splitter_Class:
    """Filters and copies paired CT images and segmentation masks using a clinical metadata CSV."""

    def __init__(
        self,
        image_source_dir,
        label_source_dir,
        metadata_csv_path,
        image_dest_dir,
        label_dest_dir,
        patient_col="patient number",
        slice_col="SliceNumber",
    ):
        self.image_source_dir = os.path.abspath(os.path.expanduser(image_source_dir))
        self.label_source_dir = os.path.abspath(os.path.expanduser(label_source_dir))
        self.metadata_csv_path = os.path.abspath(os.path.expanduser(metadata_csv_path))
        self.image_dest_dir = os.path.abspath(os.path.expanduser(image_dest_dir))
        self.label_dest_dir = os.path.abspath(os.path.expanduser(label_dest_dir))
        self.patient_col = patient_col
        self.slice_col = slice_col

    def _target_keys_from_csv(self):
        df_local = pd.read_csv(self.metadata_csv_path)
        return {
            f"{row[self.patient_col]}_{row[self.slice_col]}"
            for _, row in df_local.iterrows()
        }

    @staticmethod
    def _extract_file_key(filename_local):
        parts = os.path.splitext(filename_local)[0].split("_")
        if len(parts) >= 2:
            return f"{parts[0]}_{parts[1]}"
        return parts[0]

    def _copy_matching(self, src_dir, dst_dir, target_keys):
        if not os.path.isdir(src_dir):
            raise FileNotFoundError(f"Source directory not found: {src_dir}")
        os.makedirs(dst_dir, exist_ok=True)
        copied = []
        for fname in sorted(os.listdir(src_dir)):
            if fname.startswith(".") or not os.path.isfile(os.path.join(src_dir, fname)):
                continue
            if self._extract_file_key(fname) in target_keys:
                shutil.copy2(os.path.join(src_dir, fname), os.path.join(dst_dir, fname))
                copied.append(fname)
        return copied

    def make_copier(self):
        target_keys = self._target_keys_from_csv()
        copied_labels = self._copy_matching(self.label_source_dir, self.label_dest_dir, target_keys)
        copied_images = self._copy_matching(self.image_source_dir, self.image_dest_dir, target_keys)
        print(
            f"[CT-Hemo-Mask2YOLO] Cohort split complete: "
            f"{len(copied_images)} image(s), {len(copied_labels)} mask(s) copied."
        )
        return {"images": len(copied_images), "labels": len(copied_labels)}
