import os
import csv
import cv2
import time
import subprocess

RTSP_URL = "rtsp://10.0.48.103/h264"
OUTPUT_DIR = "record_output"
FRAMES_DIR = os.path.join(OUTPUT_DIR, "frames")
CSV_PATH = os.path.join(OUTPUT_DIR, "frames_timestamps.csv")
VIDEO_PATH = os.path.join(OUTPUT_DIR, "video.mp4")

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(FRAMES_DIR, exist_ok=True)

def start_ffmpeg():
    command = [
        "ffmpeg",
        "-y",
        "-rtsp_transport", "tcp",
        "-i", RTSP_URL,
        "-c", "copy",
        VIDEO_PATH
    ]
    return subprocess.Popen(command, stdin=subprocess.PIPE)

os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = "rtsp_transport;tcp"

ffmpeg_process = start_ffmpeg()
cap = cv2.VideoCapture(RTSP_URL, cv2.CAP_FFMPEG)

if not cap.isOpened():
    if ffmpeg_process.poll() is None:
        ffmpeg_process.stdin.write(b"q\n")
        ffmpeg_process.stdin.flush()
        ffmpeg_process.wait()
    raise SystemExit

csv_file = open(CSV_PATH, "w", newline="", encoding="utf-8")
writer_csv = csv.writer(csv_file)
writer_csv.writerow(["frame_filename", "timestamp"])
csv_file.flush()

cv2.namedWindow("frame", cv2.WINDOW_NORMAL)
cv2.resizeWindow("frame", 900, 600)

frame_id = 0

try:
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        timestamp = time.time()
        frame_name = f"frame_{frame_id:06d}.jpg"
        frame_path = os.path.join(FRAMES_DIR, frame_name)

        cv2.imwrite(frame_path, frame)
        writer_csv.writerow([frame_name, f"{timestamp:.6f}"])
        csv_file.flush()

        cv2.imshow("frame", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == 27:
            break

        if cv2.getWindowProperty("frame", cv2.WND_PROP_VISIBLE) < 1:
            break

        frame_id += 1
finally:
    cap.release()
    csv_file.close()
    cv2.destroyAllWindows()

    if ffmpeg_process.poll() is None:
        ffmpeg_process.stdin.write(b"q\n")
        ffmpeg_process.stdin.flush()
        ffmpeg_process.wait()