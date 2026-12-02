
from flask import Flask, jsonify, request
from flask_cors import CORS
import mysql.connector
import subprocess
import os
import sys

from database import (
    get_connection,
    start_trip,
    stop_trip,
    get_active_trip
)

app = Flask(__name__)
CORS(app)

monitor_process = None

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CAMERA_SCRIPT = os.path.join(BASE_DIR, "ear_test.py")
MODEL_PATH = os.path.join(BASE_DIR, "models", "face_landmarker.task")


# ==========================================
# DATABASE HELPERS
# ==========================================

def get_current_driver_id():

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT driver_id
            FROM current_driver
            WHERE id = 1
        """)

        result = cursor.fetchone()

        if result:
            return result["driver_id"]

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
# HOME
# ==========================================

@app.route("/")
def home():

    return jsonify({
        "message": "Driver Fatigue API Running"
    })


# ==========================================
# DRIVER LOGIN
# ==========================================

@app.route("/driver-login", methods=["POST"])
def driver_login():

    data = request.get_json() or {}

    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({
            "success": False,
            "message": "Username and password are required"
        }), 400

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT *
            FROM drivers
            WHERE username = %s
            AND password = %s
        """, (username, password))

        driver = cursor.fetchone()

        if not driver:
            return jsonify({
                "success": False,
                "message": "Invalid username or password"
            }), 401

        cursor.execute("""
            UPDATE current_driver
            SET driver_id = %s
            WHERE id = 1
        """, (driver["id"],))

        conn.commit()

        return jsonify({
            "success": True,
            "driver_id": driver["id"],
            "name": driver["name"],
            "bus_number": driver["bus_number"],
            "route_id": driver["route_id"]
        })

    except Exception as error:
        print("Driver login error:", error)

        return jsonify({
            "success": False,
            "message": "Login failed"
        }), 500

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


# ==========================================
# DRIVER SIGNUP
# ==========================================

@app.route("/driver-signup", methods=["POST"])
def driver_signup():

    data = request.get_json() or {}

    name = data.get("name")
    username = data.get("username")
    password = data.get("password")
    bus_number = data.get("bus_number")
    route_id = data.get("route_id")

    if not all([name, username, password, bus_number, route_id]):
        return jsonify({
            "success": False,
            "message": "Please fill in all fields"
        }), 400

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO drivers
            (name, username, password, bus_number, route_id)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            name,
            username,
            password,
            bus_number,
            route_id
        ))

        conn.commit()

        return jsonify({
            "success": True,
            "message": "Driver signup successful"
        })

    except Exception as error:
        print("Driver signup error:", error)

        return jsonify({
            "success": False,
            "message": "Driver signup failed"
        }), 500

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


# ==========================================
# DRIVER EVENTS
# ==========================================

@app.route("/driver-events/<int:driver_id>")
def driver_events(driver_id):

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT *
            FROM fatigue_events
            WHERE driver_id = %s
              AND DATE(event_time) = CURDATE()
            ORDER BY id DESC
        """, (driver_id,))

        data = cursor.fetchall()

        return jsonify(data)

    except Exception as error:
        print("Driver events error:", error)
        return jsonify({"message": "Could not fetch events"}), 500

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


# ==========================================
# ALL EVENTS
# ==========================================

@app.route("/events")
def get_events():

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT *
            FROM fatigue_events
            ORDER BY id DESC
        """)

        data = cursor.fetchall()

        return jsonify(data)

    except Exception as error:
        print("Events error:", error)
        return jsonify({"message": "Could not fetch events"}), 500

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


# ==========================================
# AUTHORITY LOGIN
# ==========================================

@app.route("/authority-login", methods=["POST"])
def authority_login():

    data = request.get_json() or {}

    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({
            "success": False,
            "message": "Username and password are required"
        }), 400

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT *
            FROM authorities
            WHERE username = %s
              AND password = %s
        """, (username, password))

        authority = cursor.fetchone()

        if authority:
            return jsonify({
                "success": True,
                "authority_id": authority["id"],
                "route_id": authority["route_id"]
            })

        return jsonify({
            "success": False,
            "message": "Invalid username or password"
        }), 401

    except Exception as error:
        print("Authority login error:", error)

        return jsonify({
            "success": False,
            "message": "Authority login failed"
        }), 500

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


# ==========================================
# AUTHORITY SIGNUP
# EMAIL FIELD ADDED
# ==========================================

@app.route("/authority-signup", methods=["POST"])
def authority_signup():

    data = request.get_json() or {}

    username = data.get("username")
    password = data.get("password")
    authority_id = data.get("authority_id")
    route_id = data.get("route_id")
    email = data.get("email")

    if not all([username, password, authority_id, route_id, email]):
        return jsonify({
            "success": False,
            "message": "Please fill in all fields, including email"
        }), 400

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO authorities
            (username, password, authority_id, route_id, email)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            username,
            password,
            authority_id,
            route_id,
            email
        ))

        conn.commit()

        return jsonify({
            "success": True,
            "message": "Authority signup successful"
        })

    except Exception as error:
        print("Authority signup error:", error)

        return jsonify({
            "success": False,
            "message": "Authority signup failed"
        }), 500

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


# ==========================================
# AUTHORITY REPORT
# ==========================================

@app.route("/authority-report/<route_id>")
def authority_report(route_id):

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                d.id,
                d.name,
                d.bus_number,
                d.route_id,
                COUNT(f.id) AS total_alerts
            FROM drivers d
            LEFT JOIN fatigue_events f
                ON d.id = f.driver_id
            WHERE TRIM(d.route_id) = %s
            GROUP BY
                d.id,
                d.name,
                d.bus_number,
                d.route_id
            ORDER BY total_alerts DESC
        """, (route_id,))

        data = cursor.fetchall()

        return jsonify(data)

    except Exception as error:
        print("Authority report error:", error)
        return jsonify({"message": "Could not fetch report"}), 500

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


# ==========================================
# LIVE STATUS
# ==========================================

@app.route("/live-status")
def live_status():

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT *
            FROM live_status
            WHERE id = 1
        """)

        data = cursor.fetchone()

        return jsonify(data or {})

    except Exception as error:
        print("Live status error:", error)
        return jsonify({"message": "Could not fetch live status"}), 500

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


# ==========================================
# GET ACTIVE TRIP
# ==========================================

@app.route("/active-trip/<int:driver_id>")
def active_trip(driver_id):

    trip = get_active_trip(driver_id)

    if not trip:
        return jsonify({
            "success": True,
            "active": False,
            "message": "No active trip"
        })

    return jsonify({
        "success": True,
        "active": True,
        "trip": trip
    })


# ==========================================
# GET EVENTS FOR A TRIP
# ==========================================

@app.route("/trip-events/<int:trip_id>")
def trip_events(trip_id):

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT *
            FROM fatigue_events
            WHERE trip_id = %s
            ORDER BY id DESC
        """, (trip_id,))

        data = cursor.fetchall()

        return jsonify(data)

    except Exception as error:
        print("Trip events error:", error)
        return jsonify({"message": "Could not fetch trip events"}), 500

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


# ==========================================
# START MONITORING
# CREATE NEW TRIP AND START CAMERA
# ==========================================

@app.route("/start-monitoring", methods=["GET", "POST"])
def start_monitoring():

    global monitor_process

    try:

        driver_id = get_current_driver_id()

        if not driver_id:
            return jsonify({
                "success": False,
                "message": "Please log in as a driver first"
            }), 401

        if monitor_process is not None and monitor_process.poll() is not None:
            monitor_process = None

        if monitor_process is not None:
            return jsonify({
                "success": False,
                "message": "Monitoring is already running"
            }), 409

        # Create a fresh trip
        trip_result = start_trip(driver_id)

        if not trip_result["success"]:
            return jsonify({
                "success": False,
                "message": trip_result["message"],
                "trip_id": trip_result.get("trip_id")
            }), 400

        trip_id = trip_result["trip_id"]

        try:
            monitor_process = subprocess.Popen(
                [sys.executable, CAMERA_SCRIPT],
                cwd=BASE_DIR
            )

        except Exception as camera_error:

            print("Camera launch error:", camera_error)

            # Complete the trip if camera could not start
            stop_trip(driver_id)

            monitor_process = None

            return jsonify({
                "success": False,
                "message": "Could not start camera monitoring"
            }), 500

        return jsonify({
            "success": True,
            "message": "Monitoring started successfully",
            "trip_id": trip_id
        })

    except Exception as error:

        print("Start monitoring error:", error)

        return jsonify({
            "success": False,
            "message": "Could not start monitoring"
        }), 500


# ==========================================
# STOP MONITORING
# STOP CAMERA AND COMPLETE TRIP
# ==========================================

@app.route("/stop-monitoring", methods=["GET", "POST"])
def stop_monitoring():

    global monitor_process

    try:

        driver_id = get_current_driver_id()

        if not driver_id:
            return jsonify({
                "success": False,
                "message": "No logged-in driver found"
            }), 401

        if monitor_process is not None:

            if monitor_process.poll() is None:
                monitor_process.terminate()

                try:
                    monitor_process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    monitor_process.kill()
                    monitor_process.wait()

            monitor_process = None

        trip_result = stop_trip(driver_id)

        if not trip_result["success"]:
            return jsonify({
                "success": False,
                "message": trip_result["message"]
            }), 400

        return jsonify({
            "success": True,
            "message": "Monitoring stopped and trip completed",
            "trip_id": trip_result["trip_id"]
        })

    except Exception as error:

        print("Stop monitoring error:", error)

        return jsonify({
            "success": False,
            "message": "Could not stop monitoring"
        }), 500


# ==========================================
# RUN APP
# ==========================================

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True,
        use_reloader=False
    )
