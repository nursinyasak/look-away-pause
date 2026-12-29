"""Ekrana bakmayinca videoyu durduran uygulama.

Pencere tuslari: a = ac/kapat, k = kalibre et, q = cikis
"""
import asyncio
import math
import time
import urllib.request
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np
from winrt.windows.media.control import (
    GlobalSystemMediaTransportControlsSessionManager as MediaManager,
    GlobalSystemMediaTransportControlsSessionPlaybackStatus as Status,
)

MODEL_URL = ("https://storage.googleapis.com/mediapipe-models/face_landmarker/"
             "face_landmarker/float16/1/face_landmarker.task")
MODEL_PATH = Path(__file__).with_name("face_landmarker.task")

YAW_LIMIT = 25      # saga/sola donme siniri (derece)
PITCH_LIMIT = 20    # yukari/asagi siniri (derece)
PAUSE_AFTER = 0.9   # bu kadar saniye bakilmazsa durdur
RESUME_AFTER = 0.4  # bu kadar saniye bakilirsa devam et
WINDOW = "Bakinca Oynat"
BROWSERS = ("chrome", "msedge", "firefox", "brave", "opera")  # Spotify burada yok


async def browser_sessions():
    manager = await MediaManager.request_async()
    return [s for s in manager.get_sessions()
            if any(b in s.source_app_user_model_id.lower() for b in BROWSERS)]


async def pause_video():
    """Tarayicida oynayan videoyu durdurur. Durdurulan uygulamayi dondurur."""
    for session in await browser_sessions():
        if session.get_playback_info().playback_status == Status.PLAYING :
            if await session.try_pause_async():
                return session.source_app_user_model_id
    return None


async def resume_video(app_id):
    for session in await browser_sessions():
        if session.source_app_user_model_id == app_id:
            await session.try_play_async()


def create_detector():
    if not MODEL_PATH.exists():
        print("Model indiriliyor...")
        temp = MODEL_PATH.with_suffix(".part")
        urllib.request.urlretrieve(MODEL_URL, temp)
        temp.replace(MODEL_PATH)
    vision = mp.tasks.vision
    options = vision.FaceLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_buffer=MODEL_PATH.read_bytes()),
        running_mode=vision.RunningMode.VIDEO,
        num_faces=1,
        output_facial_transformation_matrixes=True,
        output_face_blendshapes=True,
    )
    return vision.FaceLandmarker.create_from_options(options)


def head_angles(matrix):
    """Donusum matrisinden basin yaw ve pitch acilarini hesaplar."""
    r = np.array(matrix)[:3, :3]
    yaw = math.degrees(math.atan2(-r[2, 0], math.hypot(r[0, 0], r[1, 0])))
    pitch = math.degrees(math.atan2(r[2, 1], r[2, 2]))
    return yaw, pitch

def eyes_away(blendshapes):
    s = {c.category_name: c.score for c in blendshapes}
    left = (s["eyeLookOutLeft"] + s["eyeLookInRight"]) / 2
    right = (s["eyeLookInLeft"] + s["eyeLookOutRight"]) / 2
    down = (s["eyeLookDownLeft"] + s["eyeLookDownRight"]) / 2
    closed = min(s["eyeBlinkLeft"], s["eyeBlinkRight"])
    return max(left, right) > 0.55 or down > 0.65 or closed > 0.5

def main():
    detector = create_detector()
    camera = None
    enabled = True
    paused_app = None      # bizim durdurdugumuz tarayici
    neutral = (0.0, 0.0)   # ekrana bakarkenki bas acisi
    since = None           # durum degisikliginin basladigi an

    while True:
        smooth = None
        angles = None
        if enabled:
            if camera is None:
                camera = cv2.VideoCapture(0)
            ok, frame = camera.read()
            if not ok:
                print("Kamera okunamadi.")
                break

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            result = detector.detect_for_video(image, int(time.monotonic() * 1000))

            looking = False
            if result.facial_transformation_matrixes:
                new = np.array(head_angles(result.facial_transformation_matrixes[0]))
                smooth = new if smooth is None else 0.7 * smooth + 0.3 * new
                angles = tuple(smooth)
                looking = (abs(angles[0] - neutral[0]) < YAW_LIMIT
                    and abs(angles[1] - neutral[1]) < PITCH_LIMIT
                    and not eyes_away(result.face_blendshapes[0]))

            # Bakiyorsa ve biz durdurduysak, ya da bakmiyorsa ve oynuyorsa
            if looking == bool(paused_app):
                since = since or time.monotonic()
                delay = RESUME_AFTER if paused_app else PAUSE_AFTER
                if time.monotonic() - since >= delay:
                    if paused_app:
                        asyncio.run(resume_video(paused_app))
                        paused_app = None
                    else:
                        paused_app = asyncio.run(pause_video())
                    since = None
            else:
                since = None

            view = cv2.flip(frame, 1)
            text = "BAKIYOR" if looking else "BAKMIYOR"
            color = (0, 200, 0) if looking else (0, 0, 255)
        else:
            view = np.zeros((480, 640, 3), dtype=np.uint8)
            text, color = "KAPALI", (200, 200, 200)

        cv2.putText(view, text, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
        cv2.putText(view, "a: ac/kapat  k: kalibre  q: cikis", (20, view.shape[0] - 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        cv2.imshow(WINDOW, view)

        key = cv2.waitKey(30) & 0xFF
        if key == ord("q") or cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) < 1:
            break
        if key == ord("k") and angles:
            neutral = angles
            print("Kalibre edildi:", neutral)
        if key == ord("a"):
            enabled = not enabled
            paused_app, since = None, None
            if not enabled and camera is not None:
                camera.release()
                camera = None

    if camera is not None:
        camera.release()
    cv2.destroyAllWindows()
    detector.close()


if __name__ == "__main__":
    main()