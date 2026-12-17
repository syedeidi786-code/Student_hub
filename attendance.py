"""attendance.py - MySQL-based attendance management."""

from database.db import get_connection


def save_day(day, statuses):
    """Save attendance for multiple students on one day."""

    conn = get_connection()

    if conn is None:
        return

    cursor = conn.cursor()

    try:
        for roll_no, status in statuses.items():

            cursor.execute(
                "SELECT student_id FROM students WHERE roll_no = %s",
                (roll_no,)
            )

            result = cursor.fetchone()

            if result:
                student_id = result[0]

                cursor.execute("""
                    INSERT INTO attendance
                    (student_id, attendance_date, status)
                    VALUES (%s, %s, %s)
                    ON DUPLICATE KEY UPDATE status = %s
                """, (student_id, day, status, status))

        conn.commit()

    except Exception as e:
        conn.rollback()
        print("Attendance error:", e)

    finally:
        cursor.close()
        conn.close()


def get_status(roll_no, day):
    """Return Present, Absent or None."""

    conn = get_connection()

    if conn is None:
        return None

    cursor = conn.cursor()

    cursor.execute("""
        SELECT a.status
        FROM attendance a
        JOIN students s ON a.student_id = s.student_id
        WHERE s.roll_no = %s AND a.attendance_date = %s
    """, (roll_no, day))

    result = cursor.fetchone()

    cursor.close()
    conn.close()

    return result[0] if result else None


def get_records(roll_no):
    """Return all attendance records, newest first."""

    conn = get_connection()

    if conn is None:
        return []

    cursor = conn.cursor()

    cursor.execute("""
        SELECT a.attendance_date, a.status
        FROM attendance a
        JOIN students s ON a.student_id = s.student_id
        WHERE s.roll_no = %s
        ORDER BY a.attendance_date DESC
    """, (roll_no,))

    records = cursor.fetchall()

    cursor.close()
    conn.close()

    return [(str(day), status) for day, status in records]


def calculate_summary(roll_no):
    """Calculate attendance percentage."""

    records = get_records(roll_no)

    present = sum(1 for day, status in records if status == "Present")
    absent = sum(1 for day, status in records if status == "Absent")

    total = present + absent

    percentage = None

    if total > 0:
        percentage = round(present / total * 100, 1)

    return {
        "present": present,
        "absent": absent,
        "total": total,
        "percentage": percentage
    }


def today_summary(day):
    """Return present and marked student counts for a date."""

    conn = get_connection()

    if conn is None:
        return 0, 0

    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            SUM(status = 'Present'),
            COUNT(*)
        FROM attendance
        WHERE attendance_date = %s
    """, (day,))

    result = cursor.fetchone()

    cursor.close()
    conn.close()

    return (result[0] or 0), result[1]


def delete_attendance(roll_no):
    """Delete attendance records for a student."""

    conn = get_connection()

    if conn is None:
        return

    cursor = conn.cursor()

    cursor.execute("""
        DELETE a FROM attendance a
        JOIN students s ON a.student_id = s.student_id
        WHERE s.roll_no = %s
    """, (roll_no,))

    conn.commit()

    cursor.close()
    conn.close()