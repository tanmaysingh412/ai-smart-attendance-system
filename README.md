# AI Smart Attendance System

A desktop facial-recognition attendance application built with Python, OpenCV, CustomTkinter, and MySQL.

## Features

- Capture face images using a webcam
- Train an LBPH face-recognition model
- Recognize registered students
- Save attendance records to MySQL
- View branch-wise attendance logs

## Privacy notice

Face images, trained biometric models, student lists, `.env` files, and database exports are intentionally excluded from Git. Do not commit real biometric or personal data to a public repository.

## Requirements

- Python 3.10 or newer
- MySQL Server
- Webcam
- Windows, Linux, or macOS desktop environment

## Installation

```bash
git clone YOUR_REPOSITORY_URL
cd face2
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Linux/macOS:

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

## Database setup

Run `database.sql` in MySQL:

```bash
mysql -u root -p < database.sql
```

Copy the environment template:

Windows:

```powershell
Copy-Item .env.example .env
```

Linux/macOS:

```bash
cp .env.example .env
```

Edit `.env` and enter your local MySQL credentials.

## Student data setup

Copy the example student file:

Windows:

```powershell
Copy-Item students.example.txt students.txt
```

Linux/macOS:

```bash
cp students.example.txt students.txt
```

Keep the first line as `none`. The student roll number used during capture must match the corresponding line index in `students.txt`.

## Run the project

1. Capture face images:

```bash
python 1_capture.py
```

2. Train the model:

```bash
python 2_train.py
```

3. Start the attendance application:

```bash
python 3_main_ui.py
```

Press `Q` to close the camera window.

## Important

This project is intended for consent-based educational use. Obtain permission before collecting or processing anyone's face data.
