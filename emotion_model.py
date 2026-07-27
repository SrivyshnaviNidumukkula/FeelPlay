import cv2
from fer import FER


def detect_emotion(frame):
    try:
        detector = FER(mtcnn=True)

        # Browser image may arrive in BGR format
        result = detector.detect_emotions(frame)

        if not result:
            return "neutral"

        emotions = result[0]["emotions"]

        detected_emotion = max(emotions, key=emotions.get)

        return detected_emotion

    except Exception as e:
        print("Emotion detection error:", e)
        return "neutral"
    