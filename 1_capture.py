import cv2
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATASET_DIR = BASE_DIR / "dataset"


def collect_data() -> None:
    DATASET_DIR.mkdir(exist_ok=True)

    face_detector = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )
    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        raise RuntimeError("Camera could not be opened.")

    face_id = input("Enter student roll number (numbers only): ").strip()
    if not face_id.isdigit():
        camera.release()
        raise ValueError("Roll number must contain digits only.")

    print("[INFO] Look at the camera. Press Q to stop.")
    count = 0

    try:
        while True:
            ok, frame = camera.read()
            if not ok:
                print("[ERROR] Could not read from camera.")
                break

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_detector.detectMultiScale(gray, 1.3, 5)

            for x, y, width, height in faces:
                count += 1
                output_path = DATASET_DIR / f"User.{face_id}.{count}.jpg"
                cv2.imwrite(str(output_path), gray[y : y + height, x : x + width])
                cv2.rectangle(
                    frame,
                    (x, y),
                    (x + width, y + height),
                    (255, 0, 0),
                    2,
                )

            cv2.imshow("Capturing...", frame)
            if cv2.waitKey(1) & 0xFF == ord("q") or count >= 50:
                break
    finally:
        camera.release()
        cv2.destroyAllWindows()

    print(f"[SUCCESS] {count} images captured.")


if __name__ == "__main__":
    collect_data()
