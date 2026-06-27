import cv2
import numpy as np
from PIL import Image
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATASET_DIR = BASE_DIR / "dataset"
TRAINER_DIR = BASE_DIR / "trainer"
TRAINER_FILE = TRAINER_DIR / "trainer.yml"


def train_model() -> None:
    if not DATASET_DIR.exists():
        raise FileNotFoundError("dataset folder not found. Run 1_capture.py first.")

    TRAINER_DIR.mkdir(exist_ok=True)

    recognizer = cv2.face.LBPHFaceRecognizer_create()
    detector = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )

    image_paths = [
        path for path in DATASET_DIR.iterdir()
        if path.is_file() and path.suffix.lower() in {".jpg", ".jpeg", ".png"}
    ]

    if not image_paths:
        raise RuntimeError("No face images found in dataset.")

    face_samples: list[np.ndarray] = []
    ids: list[int] = []

    for image_path in image_paths:
        try:
            face_id = int(image_path.name.split(".")[1])
        except (IndexError, ValueError):
            print(f"[WARNING] Skipping invalid filename: {image_path.name}")
            continue

        image = Image.open(image_path).convert("L")
        image_array = np.array(image, "uint8")
        faces = detector.detectMultiScale(image_array)

        for x, y, width, height in faces:
            face_samples.append(image_array[y : y + height, x : x + width])
            ids.append(face_id)

    if not face_samples:
        raise RuntimeError("No valid faces were detected in the dataset.")

    recognizer.train(face_samples, np.array(ids))
    recognizer.write(str(TRAINER_FILE))
    print(f"[INFO] {len(np.unique(ids))} faces trained.")


if __name__ == "__main__":
    train_model()
