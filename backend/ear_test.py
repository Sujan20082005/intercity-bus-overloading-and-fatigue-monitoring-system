
import os
import cv2
import mediapipe as mp
import numpy as np
import status

from mediapipe.tasks.python import vision
from mediapipe.tasks.python import BaseOptions

from database import (
    get_connection,
    save_event,
    mark_escalation_sent
)

from email_alert import send_fatigue_email
from alarm import play_alarm


# ==========================================
# EAR CALCULATION
# ==========================================

def calculate_ear(landmarks, eye_points, w, h):

    p1 = np.array([
        landmarks[eye_points[0]].x * w,
        landmarks[eye_points[0]].y * h
    ])

    p2 = np.array([
        landmarks[eye_points[1]].x * w,
        landmarks[eye_points[1]].y * h
    ])

    p3 = np.array([
        landmarks[eye_points[2]].x * w,
        landmarks[eye_points[2]].y * h
    ])

    p4 = np.array([
        landmarks[eye_points[3]].x * w,
        landmarks[eye_points[3]].y * h
    ])

    vertical = np.linalg.norm(p2 - p3)
    horizontal = np.linalg.norm(p1 - p4)

    if horizontal == 0:
        return 0.0

    return vertical / horizontal


# ==========================================
# MODEL CONFIGURATION
# ==========================================

model_path = os.path.join(
    os.path.dirname(__file__),
    "models",
    "face_landmarker.task"
)

print("Model path:", model_path)

if not os.path.exists(model_path):
    raise FileNotFoundError(
        "Face landmarker model not found: " + model_path
    )

print("Model exists:", os.path.exists(model_path))
print("Model size:", os.path.getsize(model_path))

base_options = BaseOptions(
    model_asset_path=model_path
)

options = vision.FaceLandmarkerOptions(
    base_options=base_options,
    num_faces=1
)

detector = vision.FaceLandmarker.create_from_options(
    options
)


# ==========================================
# CAMERA CONFIGURATION
# ==========================================

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    detector.close()
    raise RuntimeError("Camera could not be opened.")


# ==========================================
# DETECTION SETTINGS
# ==========================================

LEFT_EYE = [33, 159, 145, 133]
RIGHT_EYE = [362, 386, 374, 263]

NOSE_TIP = 1
CHIN = 152

HEAD_THRESHOLD = 0.13
EAR_THRESHOLD = 0.20

CONSEC_FRAMES = 15
EYE_CLOSED_FRAMES = 5

COUNTER = 0
EYE_COUNTER = 0
ALERT_SENT = False


# ==========================================
# GET CURRENT DRIVER
# ==========================================

def get_current_driver_id():

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT driver_id
            FROM current_driver
            WHERE id = 1
        """)

        row = cursor.fetchone()

        if row:
            return row[0]

        print("No logged-in driver found.")
        return None

    except Exception as error:
        print("Current driver lookup error:", error)
        return None

    finally:
        if cursor:
            cursor.close()

        if conn and conn.is_connected():
            conn.close()


# ==========================================
# SAVE EVENT AND CHECK EMAIL THRESHOLD
# ==========================================

def process_drowsy_event():

    current_driver_id = get_current_driver_id()

    if not current_driver_id:
        print("Cannot save event: no current driver.")
        return

    result = save_event(
        current_driver_id,
        "DROWSY"
    )

    if not result:
        print("Drowsy event could not be saved.")
        return

    alert_count = result["alert_count"]

    print("Current trip alert count:", alert_count)

    if not result.get("escalation_required"):
        print("Email notification not required yet.")
        return

    driver = result["driver"]
    authority = result["authority"]
    trip_id = result["trip_id"]

    print("--------------------------------")
    print("11TH DROWSY EVENT REACHED!")
    print("Driver:", driver["name"])
    print("Bus:", driver["bus_number"])
    print("Route:", driver["route_id"])
    print("Authority:", authority["username"])
    print("Sending email to:", authority["email"])
    print("--------------------------------")

    # Send email to route authority
    email_sent = send_fatigue_email(
        driver,
        authority,
        alert_count
    )

    if email_sent:

        # Record successful notification
        recorded = mark_escalation_sent(
            trip_id,
            alert_count
        )

        if recorded:
            print("SUCCESS: Authority email sent and recorded!")
        else:
            print(
                "WARNING: Email sent, but database recording failed."
            )

    else:
        print(
            "Email sending failed. Notification not recorded."
        )


# ==========================================
# MAIN CAMERA LOOP
# ==========================================

try:

    while True:

        ret, frame = cap.read()

        if not ret:
            print("Unable to read camera frame.")
            break

        rgb = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb
        )

        detection_result = detector.detect(mp_image)

        driver_status = "NO FACE"

        if len(detection_result.face_landmarks) > 0:

            h, w, _ = frame.shape

            landmarks = detection_result.face_landmarks[0]

            # Calculate left eye EAR
            left_ear = calculate_ear(
                landmarks,
                LEFT_EYE,
                w,
                h
            )

            # Calculate right eye EAR
            right_ear = calculate_ear(
                landmarks,
                RIGHT_EYE,
                w,
                h
            )

            ear = (left_ear + right_ear) / 2

            nose_y = landmarks[NOSE_TIP].y
            chin_y = landmarks[CHIN].y

            head_distance = abs(chin_y - nose_y)

            head_down = head_distance < HEAD_THRESHOLD

            print(
                f"EAR={ear:.3f} COUNTER={COUNTER}"
            )

            # ==================================
            # EYE CLOSURE DETECTION
            # ==================================

            if ear < EAR_THRESHOLD:
                EYE_COUNTER += 1
            else:
                EYE_COUNTER = 0

            if EYE_COUNTER >= EYE_CLOSED_FRAMES:
                driver_status = "EYES CLOSED"
            else:
                driver_status = "SAFE"

            if head_down:
                driver_status = "HEAD DOWN"

            # ==================================
            # DROWSINESS DETECTION
            # ==================================

            if ear < EAR_THRESHOLD or head_down:

                COUNTER += 1

                if COUNTER >= CONSEC_FRAMES:

                    driver_status = "DROWSY"

                    # Activate local buzzer
                    play_alarm()

                    # Save one event per drowsy episode
                    if not ALERT_SENT:

                        print("DROWSY EVENT DETECTED!")

                        process_drowsy_event()

                        ALERT_SENT = True

            else:

                COUNTER = 0
                ALERT_SENT = False

            # ==================================
            # UPDATE LIVE STATUS
            # ==================================

            status.CURRENT_EAR = round(ear, 3)
            status.CURRENT_STATUS = driver_status

            conn = None
            cursor = None

            try:
                conn = get_connection()
                cursor = conn.cursor()

                cursor.execute("""
                    UPDATE live_status
                    SET ear = %s,
                        status = %s
                    WHERE id = 1
                """, (
                    float(ear),
                    driver_status
                ))

                conn.commit()

            except Exception as error:
                print("Live status update error:", error)

            finally:
                if cursor:
                    cursor.close()

                if conn and conn.is_connected():
                    conn.close()

            # ==================================
            # DISPLAY EAR
            # ==================================

            cv2.putText(
                frame,
                f"EAR: {ear:.2f}",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2
            )

        # ======================================
        # DISPLAY DRIVER STATUS
        # ======================================

        if driver_status == "SAFE":
            color = (0, 255, 0)

        elif driver_status == "EYES CLOSED":
            color = (0, 165, 255)

        elif driver_status == "HEAD DOWN":
            color = (0, 255, 255)

        elif driver_status == "DROWSY":
            color = (0, 0, 255)

        else:
            color = (255, 255, 255)

        cv2.putText(
            frame,
            driver_status,
            (20, 90),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            color,
            2
        )

        cv2.imshow("Driver Fatigue Monitoring System", frame)

        # ESC to close camera
        if cv2.waitKey(1) & 0xFF == 27:
            break

finally:

    cap.release()
    detector.close()
    cv2.destroyAllWindows()

    print("Camera monitoring stopped.")
