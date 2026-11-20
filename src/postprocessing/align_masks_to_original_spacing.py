import os
import glob
import argparse
import SimpleITK as sitk


def parse_args():
    parser = argparse.ArgumentParser(
        description="Align segmentation masks to RAI and normalize voxel spacing.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )

    required = parser.add_argument_group("required arguments")

    required.add_argument(
        "-i",
        "--input_dir",
        type=str,
        help="Define directory containing the segmentation masks in .mha format.",
        required=True,
    )

    required.add_argument(
        "-r",
        "--reference_dir",
        type=str,
        help="Define directory containing the original scans in .mha format. This is used to obtain the original orientation and spacing.",
        required=True,
    )

    required.add_argument(
        "-o",
        "--output_dir",
        type=str,
        help="Define output directory.",
        required=True,
    )

    return parser.parse_args()


def main():
    # load args
    args = parse_args()

    os.makedirs(args.output_dir, exist_ok=True)

    file_list = glob.glob(os.path.join(args.input_dir, "*.mha"))
    for full_path in file_list:
        try:
            print(f"Processing {full_path}...")

            # Load reference image

            name = os.path.basename(full_path)[:-4]
            path_original_img = os.path.join(args.reference_dir, f"{name}_0000.mha")

            image_original = sitk.ReadImage(path_original_img)
            image_new = sitk.ReadImage(full_path)

            print(f"original image direction: {image_original.GetDirection()}")

            image_new.SetDirection(image_original.GetDirection())
            image_new.SetOrigin(image_original.GetOrigin())

            resample = sitk.ResampleImageFilter()
            resample.SetReferenceImage(image_original)
            resample.SetInterpolator(sitk.sitkNearestNeighbor)
            resample.SetDefaultPixelValue(0)
            resample.SetOutputPixelType(image_new.GetPixelID())

            resampled_img = resample.Execute(image_new)

            # Save the processed image
            filename = os.path.basename(full_path)
            output_path = os.path.join(args.output_dir, filename)
            sitk.WriteImage(resampled_img, output_path, useCompression=True)

            print(f"Saved processed file to {output_path}\n")

        except Exception as e:
            print(f"Failed to process {full_path}: {e}\n")

    print("Batch processing completed.")


if __name__ == "__main__":
    main()
