# generate_embeddings.py
# Run this ONCE after adding new teachers to dataset
# It scans all teacher images and saves face embeddings

import cv2
import os
import numpy as np
from deepface import DeepFace
from config import DATASET_DIR, EMBEDDINGS_FILE, NAMES_FILE, EMBEDDINGS_DIR

# ─────────────────────────────────────────────
# SUPPORTED IMAGE FORMATS
# ─────────────────────────────────────────────
SUPPORTED = {".jpg", ".jpeg", ".png", ".bmp"}


def get_embedding(img_path: str):
    """
    Extract face embedding from image using Facenet.
    Returns numpy array or None if face not found.
    """
    try:
        result = DeepFace.represent(
            img_path         = img_path,
            model_name       = "Facenet",
            detector_backend = "opencv",
            enforce_detection= False,
        )
        if result and len(result) > 0:
            return np.array(result[0]["embedding"])
    except Exception as e:
        print(f"  [ERROR] {img_path}: {e}")
    return None


def generate_embeddings():
    """
    Walk through dataset folder, extract embeddings for all teacher images,
    and save them as .npy files.
    """
    print("\n" + "─" * 50)
    print("  Generating Face Embeddings")
    print("─" * 50)

    # Check dataset folder
    if not os.path.isdir(DATASET_DIR):
        print(f"[ERROR] Dataset folder not found: {DATASET_DIR}")
        return

    # Create embeddings folder
    os.makedirs(EMBEDDINGS_DIR, exist_ok=True)

    all_embeddings = []
    all_names      = []
    total_images   = 0
    skipped        = 0

    # Walk through each teacher folder
    teachers = sorted(os.listdir(DATASET_DIR))
    print(f"\n  Found {len(teachers)} teacher folders\n")

    for teacher_name in teachers:
        teacher_path = os.path.join(DATASET_DIR, teacher_name)

        # Skip files (only process folders)
        if not os.path.isdir(teacher_path):
            continue

        # Get all images in folder
        images = [
            f for f in os.listdir(teacher_path)
            if os.path.splitext(f)[1].lower() in SUPPORTED
        ]

        if not images:
            print(f"  ⚠️  {teacher_name} — No images found, skipping")
            continue

        print(f"  Processing: {teacher_name} ({len(images)} images)")
        teacher_embeddings = 0

        for img_file in images:
            img_path  = os.path.join(teacher_path, img_file)
            embedding = get_embedding(img_path)

            if embedding is not None:
                all_embeddings.append(embedding)
                all_names.append(teacher_name)
                teacher_embeddings += 1
                total_images += 1
            else:
                skipped += 1

        print(f"  ✅  {teacher_name} — {teacher_embeddings}/{len(images)} embeddings saved")

    # Save embeddings
    if all_embeddings:
        np.save(EMBEDDINGS_FILE, np.array(all_embeddings))
        np.save(NAMES_FILE,      np.array(all_names))

        print("\n" + "─" * 50)
        print(f"  ✅ Total embeddings saved : {total_images}")
        print(f"  ⚠️  Skipped (no face)     : {skipped}")
        print(f"  📁 Saved to               : {EMBEDDINGS_DIR}")
        print("─" * 50)
        print("\n  Now run: python recognize.py\n")
    else:
        print("\n[ERROR] No embeddings generated! Check your dataset images.")


if __name__ == "__main__":
    generate_embeddings()