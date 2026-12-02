import cv2
from fatigue_detector import detect_ear

cap = cv2.VideoCapture(0)

while True:

    ret, frame = cap.read()

    ear = detect_ear(frame)

    if ear:
        cv2.putText(
            frame,
            f"EAR: {ear}",
            (30, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 0),
            2
        )

    cv2.imshow("EAR Detection", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()