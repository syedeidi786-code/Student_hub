
"""marks.py - enter marks, then work out total, percentage and grade."""

from database.db import get_connection

SUBJECTS = ["English", "Mathematics", "Science"]
MAX_MARKS = 100


def load_marks():
    """Read all marks in {student_id: {subject: marks}} format."""
    connection = get_connection()

    if connection is None:
        return {}

    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT s.roll_no, m.subject, m.marks_obtained
            FROM marks m
            JOIN students s ON m.student_id = s.student_id
        """
        cursor.execute(query)
        rows = cursor.fetchall()

        data = {}

        for row in rows:
            roll_no = row["roll_no"]

            if roll_no not in data:
                data[roll_no] = {}

            data[roll_no][row["subject"]] = row["marks_obtained"]

        return data

    except Exception as e:
        print("Error loading marks:", e)
        return {}

    finally:
        cursor.close()
        connection.close()


def save_marks(roll_no, subject_marks):
    """Save or replace the marks of one student."""
    connection = get_connection()

    if connection is None:
        return

    cursor = connection.cursor()

    try:
        cursor.execute(
            "SELECT student_id FROM students WHERE roll_no = %s",
            (roll_no,)
        )

        student = cursor.fetchone()

        if student is None:
            return

        student_id = student[0]

        for subject, score in subject_marks.items():
            query = """
                INSERT INTO marks
                    (student_id, subject, marks_obtained, total_marks)
                VALUES (%s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                    marks_obtained = VALUES(marks_obtained),
                    total_marks = VALUES(total_marks)
            """

            cursor.execute(
                query,
                (student_id, subject, score, MAX_MARKS)
            )

        connection.commit()

    except Exception as e:
        connection.rollback()
        print("Error saving marks:", e)

    finally:
        cursor.close()
        connection.close()


def get_marks(roll_no):
    """Return marks of one student, or None if not entered yet."""
    connection = get_connection()

    if connection is None:
        return None

    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT m.subject, m.marks_obtained
            FROM marks m
            JOIN students s ON m.student_id = s.student_id
            WHERE s.roll_no = %s
        """

        cursor.execute(query, (roll_no,))
        rows = cursor.fetchall()

        if not rows:
            return None

        return {
            row["subject"]: row["marks_obtained"]
            for row in rows
        }

    except Exception as e:
        print("Error getting marks:", e)
        return None

    finally:
        cursor.close()
        connection.close()


def delete_marks(roll_no):
    """Delete all marks belonging to one student."""
    connection = get_connection()

    if connection is None:
        return

    cursor = connection.cursor()

    try:
        query = """
            DELETE m
            FROM marks m
            JOIN students s ON m.student_id = s.student_id
            WHERE s.roll_no = %s
        """

        cursor.execute(query, (roll_no,))
        connection.commit()

    except Exception as e:
        connection.rollback()
        print("Error deleting marks:", e)

    finally:
        cursor.close()
        connection.close()


def get_grade(percentage):
    if percentage >= 90:
        return "A+"
    if percentage >= 80:
        return "A"
    if percentage >= 70:
        return "B"
    if percentage >= 60:
        return "C"
    if percentage >= 50:
        return "D"
    return "F"


def calculate_result(subject_marks):
    """Return total, percentage and grade."""

    total = 0

    for subject in SUBJECTS:
        total += subject_marks.get(subject, 0)

    percentage = round(
        total / (MAX_MARKS * len(SUBJECTS)) * 100, 2
    )

    return {
        "total": total,
        "percentage": percentage,
        "grade": get_grade(percentage),
    }
