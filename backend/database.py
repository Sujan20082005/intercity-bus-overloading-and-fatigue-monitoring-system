
import mysql.connector
from datetime import datetime


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="tiger",
        database="driver_fatigue"
    )


# ==========================================
# GET DRIVER DETAILS
# ==========================================

def get_driver(driver_id):
    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                id,
                name,
                username,
                TRIM(bus_number) AS bus_number,
                TRIM(route_id) AS route_id
            FROM drivers
            WHERE id = %s
        """, (driver_id,))

        return cursor.fetchone()

    except Exception as error:
        print("Driver lookup error:", error)
        return None

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


# ==========================================
# GET ACTIVE TRIP
# ==========================================

def get_active_trip(driver_id):
    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT *
            FROM trips
            WHERE driver_id = %s
              AND status = 'ACTIVE'
            ORDER BY id DESC
            LIMIT 1
        """, (driver_id,))

        return cursor.fetchone()

    except Exception as error:
        print("Active trip lookup error:", error)
        return None

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


# ==========================================
# START NEW TRIP
# ==========================================

def start_trip(driver_id):
    conn = None
    cursor = None

    try:
        conn = get_connection()
        conn.start_transaction()

        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                id,
                TRIM(route_id) AS route_id,
                TRIM(bus_number) AS bus_number
            FROM drivers
            WHERE id = %s
            FOR UPDATE
        """, (driver_id,))

        driver = cursor.fetchone()

        if not driver:
            conn.rollback()
            return {
                "success": False,
                "message": "Driver not found"
            }

        if not driver["route_id"] or not driver["bus_number"]:
            conn.rollback()
            return {
                "success": False,
                "message": "Driver route or bus number is missing"
            }

        cursor.execute("""
            SELECT id
            FROM trips
            WHERE driver_id = %s
              AND status = 'ACTIVE'
            LIMIT 1
        """, (driver_id,))

        active_trip = cursor.fetchone()

        if active_trip:
            conn.rollback()
            return {
                "success": False,
                "message": "An active trip already exists",
                "trip_id": active_trip["id"]
            }

        cursor.execute("""
            INSERT INTO trips
            (
                driver_id,
                route_id,
                bus_number,
                start_time,
                alert_count,
                status
            )
            VALUES (%s, %s, %s, %s, 0, 'ACTIVE')
        """, (
            driver_id,
            driver["route_id"],
            driver["bus_number"],
            datetime.now()
        ))

        trip_id = cursor.lastrowid
        conn.commit()

        print("--------------------------------")
        print("NEW TRIP STARTED")
        print("Trip ID:", trip_id)
        print("Driver ID:", driver_id)
        print("Route:", driver["route_id"])
        print("Bus:", driver["bus_number"])
        print("--------------------------------")

        return {
            "success": True,
            "trip_id": trip_id,
            "message": "Trip started successfully"
        }

    except Exception as error:
        if conn and conn.is_connected():
            conn.rollback()

        print("Start trip error:", error)

        return {
            "success": False,
            "message": "Could not start trip"
        }

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


# ==========================================
# STOP ACTIVE TRIP
# ==========================================

def stop_trip(driver_id):
    conn = None
    cursor = None

    try:
        conn = get_connection()
        conn.start_transaction()

        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT id
            FROM drivers
            WHERE id = %s
            FOR UPDATE
        """, (driver_id,))

        if not cursor.fetchone():
            conn.rollback()
            return {
                "success": False,
                "message": "Driver not found"
            }

        cursor.execute("""
            SELECT id
            FROM trips
            WHERE driver_id = %s
              AND status = 'ACTIVE'
            LIMIT 1
            FOR UPDATE
        """, (driver_id,))

        trip = cursor.fetchone()

        if not trip:
            conn.rollback()
            return {
                "success": False,
                "message": "No active trip found"
            }

        cursor.execute("""
            UPDATE trips
            SET status = 'COMPLETED',
                end_time = %s
            WHERE id = %s
        """, (datetime.now(), trip["id"]))

        conn.commit()

        print("Trip completed:", trip["id"])

        return {
            "success": True,
            "trip_id": trip["id"],
            "message": "Trip completed successfully"
        }

    except Exception as error:
        if conn and conn.is_connected():
            conn.rollback()

        print("Stop trip error:", error)

        return {
            "success": False,
            "message": "Could not stop trip"
        }

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


# ==========================================
# SAVE FATIGUE EVENT
# COUNT ALERTS FOR CURRENT TRIP ONLY
# ==========================================

def save_event(driver_id, event_status):
    conn = None
    cursor = None

    try:
        conn = get_connection()
        conn.start_transaction()

        cursor = conn.cursor(dictionary=True)

        # Get driver and lock its row
        cursor.execute("""
            SELECT
                id,
                name,
                TRIM(bus_number) AS bus_number,
                TRIM(route_id) AS route_id
            FROM drivers
            WHERE id = %s
            FOR UPDATE
        """, (driver_id,))

        driver = cursor.fetchone()

        if not driver:
            conn.rollback()
            print("Driver not found:", driver_id)
            return None

        # Find active trip
        cursor.execute("""
            SELECT *
            FROM trips
            WHERE driver_id = %s
              AND status = 'ACTIVE'
            ORDER BY id DESC
            LIMIT 1
            FOR UPDATE
        """, (driver_id,))

        trip = cursor.fetchone()

        if not trip:
            conn.rollback()
            print("No active trip. Start monitoring first.")
            return None

        trip_id = trip["id"]

        # Save event against the active trip
        cursor.execute("""
            INSERT INTO fatigue_events
            (
                driver_id,
                trip_id,
                event_time,
                status
            )
            VALUES (%s, %s, %s, %s)
        """, (
            driver_id,
            trip_id,
            datetime.now(),
            event_status
        ))

        # Increment only for DROWSY events
        if event_status.upper() == "DROWSY":
            cursor.execute("""
                UPDATE trips
                SET alert_count = alert_count + 1
                WHERE id = %s
                  AND status = 'ACTIVE'
            """, (trip_id,))

        # Read updated count
        cursor.execute("""
            SELECT alert_count
            FROM trips
            WHERE id = %s
        """, (trip_id,))

        count_result = cursor.fetchone()
        total_alerts = count_result["alert_count"]

        conn.commit()

        print("--------------------------------")
        print("Driver:", driver["name"])
        print("Bus:", driver["bus_number"])
        print("Trip ID:", trip_id)
        print("Route:", trip["route_id"])
        print("Trip Fatigue Alerts:", total_alerts)
        print("--------------------------------")

        # Notification threshold = 11 DROWSY events
        if total_alerts < 11:
            return {
                "driver": driver,
                "trip_id": trip_id,
                "alert_count": total_alerts,
                "escalation_required": False
            }

        # Check if this trip already has a notification
        cursor.execute("""
            SELECT id
            FROM escalation_notifications
            WHERE trip_id = %s
            LIMIT 1
        """, (trip_id,))

        existing = cursor.fetchone()

        if existing:
            return {
                "driver": driver,
                "trip_id": trip_id,
                "alert_count": total_alerts,
                "escalation_required": False
            }

        # Find authority assigned to this route
        cursor.execute("""
            SELECT
                username,
                authority_id,
                email,
                TRIM(route_id) AS route_id
            FROM authorities
            WHERE TRIM(route_id) = %s
            LIMIT 1
        """, (trip["route_id"].strip(),))

        authority = cursor.fetchone()

        if not authority or not authority["email"]:
            print("Authority email missing for this route.")

            return {
                "driver": driver,
                "trip_id": trip_id,
                "alert_count": total_alerts,
                "escalation_required": False
            }

        print("Trip escalation threshold reached!")
        print("Authority:", authority["username"])
        print("Authority email:", authority["email"])

        return {
            "driver": driver,
            "trip_id": trip_id,
            "authority": authority,
            "alert_count": total_alerts,
            "escalation_required": True
        }

    except Exception as error:
        if conn and conn.is_connected():
            conn.rollback()

        print("Database error:", error)
        return None

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


# ==========================================
# RECORD SUCCESSFUL ESCALATION EMAIL
# ONE EMAIL PER TRIP
# ==========================================

def mark_escalation_sent(trip_id, alert_count):
    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        # Get driver and route details from trip
        cursor.execute("""
            SELECT driver_id, route_id
            FROM trips
            WHERE id = %s
        """, (trip_id,))

        trip = cursor.fetchone()

        if not trip:
            print("Trip not found. Cannot record notification.")
            return False

        # Record successful email notification
        cursor.execute("""
            INSERT INTO escalation_notifications
            (
                driver_id,
                route_id,
                alert_count,
                trip_id
            )
            VALUES (%s, %s, %s, %s)
        """, (
            trip["driver_id"],
            trip["route_id"],
            alert_count,
            trip_id
        ))

        conn.commit()

        print("--------------------------------")
        print("TRIP ESCALATION RECORDED")
        print("Trip ID:", trip_id)
        print("Driver ID:", trip["driver_id"])
        print("Route:", trip["route_id"])
        print("Alert Count:", alert_count)
        print("--------------------------------")

        return True

    except mysql.connector.IntegrityError:
        if conn and conn.is_connected():
            conn.rollback()

        print("Notification already recorded for this trip.")
        return False

    except Exception as error:
        if conn and conn.is_connected():
            conn.rollback()

        print("Failed to record escalation:", error)
        return False

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()
