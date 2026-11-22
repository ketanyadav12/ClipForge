"""Stage 4: Reframe clip to 9:16 vertical with optional face tracking."""
import logging
import os
import subprocess
from pathlib import Path

logger = logging.getLogger(__name__)

try:
    import mediapipe as mp
    import cv2
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    MEDIAPIPE_AVAILABLE = False
    logger.info("MediaPipe/OpenCV not available — using center crop")


def detect_face_x(video_path: str, start: float, end: float) -> float | None:
    """Sample frames and return average relative face-center X (0.0-1.0)."""
    if not MEDIAPIPE_AVAILABLE:
        return None
    try:
        face_det = mp.solutions.face_detection.FaceDetection(
            model_selection=1, min_detection_confidence=0.5
        )
        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS) or 25
        cap.set(cv2.CAP_PROP_POS_MSEC, start * 1000)

        positions: list[float] = []
        sample_interval = max(1, int(fps * 2))  # every 2 s
        frame_idx = 0

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            pos_ms = cap.get(cv2.CAP_PROP_POS_MSEC)
            if pos_ms > end * 1000:
                break
            if frame_idx % sample_interval == 0:
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                result = face_det.process(rgb)
                if result.detections:
                    bbox = result.detections[0].location_data.relative_bounding_box
                    cx = bbox.xmin + bbox.width / 2
                    positions.append(max(0.0, min(1.0, cx)))
            frame_idx += 1

        cap.release()
        face_det.close()
        return sum(positions) / len(positions) if positions else None
    except Exception as e:
        logger.warning(f"Face detection failed: {e}")
        return None


def get_video_dimensions(video_path: str) -> tuple[int, int]:
    """Return (width, height) using ffprobe."""
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height",
         "-of", "csv=s=x:p=0", video_path],
        capture_output=True, text=True, timeout=15,
    )
    parts = r.stdout.strip().split("x")
    if len(parts) == 2:
        return int(parts[0]), int(parts[1])
    return 1920, 1080  # fallback


def reframe(project_id: str, clip_data: dict, video_path: str) -> str:
    start = clip_data["start"]
    end = clip_data["end"]
    idx = clip_data.get("index", 0)

    storage_path = os.getenv("LOCAL_STORAGE_PATH", "./data/uploads")
    out_dir = Path(storage_path) / project_id / "clips"
    out_dir.mkdir(parents=True, exist_ok=True)
    output_path = str(out_dir / f"reframed_{idx:03d}.mp4")

    # Try face-based crop
    face_x = detect_face_x(video_path, start, end)

    src_w, src_h = get_video_dimensions(video_path)
    crop_h = src_h
    crop_w = int(src_h * 9 / 16)

    if crop_w > src_w:
        # Source is already narrow / portrait
        crop_w = src_w
        crop_h = int(src_w * 16 / 9)

    if face_x is not None:
        # Face-centered crop
        face_px = int(face_x * src_w)
        crop_x = max(0, min(src_w - crop_w, face_px - crop_w // 2))
        crop_y = max(0, (src_h - crop_h) // 2)
        vf = f"crop={crop_w}:{crop_h}:{crop_x}:{crop_y},scale=1080:1920:flags=lanczos"
    else:
        # Center crop
        vf = f"crop={crop_w}:{crop_h}:(iw-{crop_w})/2:(ih-{crop_h})/2,scale=1080:1920:flags=lanczos"

    cmd = [
        "ffmpeg", "-y",
        "-ss", str(start),
        "-to", str(end),
        "-i", video_path,
        "-vf", vf,
        "-c:v", "libx264", "-preset", "fast", "-crf", "23",
        "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart",
        output_path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if result.returncode != 0:
        raise RuntimeError(f"FFmpeg reframe failed:\n{result.stderr[-800:]}")
    return output_path
