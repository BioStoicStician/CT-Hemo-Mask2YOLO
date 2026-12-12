import argparse
import sys
from cthemoyolo import __version__
from cthemoyolo.annotator_class import Mask_To_YOLO_Annotator_Class
from cthemoyolo.cohort_splitter_class import CT_Cohort_Splitter_Class
from cthemoyolo.inspector_class import Dataset_Inspector_Class


def build_parser():
    parser = argparse.ArgumentParser(
        prog="cthemoyolo",
        description="CT-Hemo-Mask2YOLO: Brain Hemorrhage CT cohort splitter & mask-to-YOLO converter.",
    )
    parser.add_argument("-V", "--version", action="version", version=f"%(prog)s {__version__}")

    subparsers = parser.add_subparsers(dest="command", required=True)

    p_m2y = subparsers.add_parser("mask2yolo", help="Convert binary CT hemorrhage masks into YOLO .txt labels.")
    p_m2y.add_argument("--mask-dir", required=True, help="Directory containing binary segmentation masks.")
    p_m2y.add_argument("--output-dir", required=True, help="Destination directory for YOLO .txt annotation files.")
    p_m2y.add_argument("--class-id", type=int, required=True, help="YOLO integer class ID (e.g. 0..4 for ICH subtypes).")
    p_m2y.add_argument("--threshold", type=int, default=128, help="Foreground pixel threshold (default: 128).")

    p_spl = subparsers.add_parser("split", help="Copy paired CT images & masks matching a clinical metadata CSV.")
    p_spl.add_argument("--image-src", required=True, help="Source CT images directory.")
    p_spl.add_argument("--label-src", required=True, help="Source CT masks directory.")
    p_spl.add_argument("--csv", required=True, help="Cohort metadata CSV path.")
    p_spl.add_argument("--image-dst", required=True, help="Destination images directory.")
    p_spl.add_argument("--label-dst", required=True, help="Destination masks directory.")
    p_spl.add_argument("--patient-col", default="patient number", help="Patient ID column name in CSV.")
    p_spl.add_argument("--slice-col", default="SliceNumber", help="Slice number column name in CSV.")

    p_ins = subparsers.add_parser("inspect", help="Report image count and resolution summary for a directory.")
    p_ins.add_argument("--dir", required=True, help="Directory of CT images or masks to inspect.")

    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.command == "mask2yolo":
        Mask_To_YOLO_Annotator_Class(
            mask_dir_local=args.mask_dir,
            output_dir_local=args.output_dir,
            class_label_local=args.class_id,
            threshold=args.threshold,
        ).make_dir()
    elif args.command == "split":
        CT_Cohort_Splitter_Class(
            image_source_dir=args.image_src,
            label_source_dir=args.label_src,
            metadata_csv_path=args.csv,
            image_dest_dir=args.image_dst,
            label_dest_dir=args.label_dst,
            patient_col=args.patient_col,
            slice_col=args.slice_col,
        ).make_copier()
    elif args.command == "inspect":
        Dataset_Inspector_Class(args.dir).inspect()
    sys.exit(0)


if __name__ == "__main__":
    main()
