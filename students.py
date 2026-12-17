
"""students.py - everything about students: add, view, search, edit, delete."""

from database.db import get_connection

CLASS_LIST = [
    "Class 6", "Class 7", "Class 8", "Class 9",
    "Class 10", "Class 11", "Class 12"
]


def load_students():
    """Read all students from MySQL."""
    connection = get_connection()

    if connection is None:
        return []

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT roll_no, name, age, class_name, added_on
            FROM students
            ORDER BY student_id
        """)

        students = cursor.fetchall()

        for student in students:
            if student["added_on"]:
                student["added_on"] = str(student["added_on"])

        return students

    except Exception as e:
        print("Error loading students:", e)
        return []

    finally:
        cursor.close()
        connection.close()


def find_student(roll_no):
    """Find one student using roll number."""
    connection = get_connection()

    if connection is None:
        return None

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT roll_no, name, age, class_name, added_on
            FROM students
            WHERE LOWER(roll_no) = LOWER(%s)
        """, (roll_no.strip(),))

        student = cursor.fetchone()

        if student and student["added_on"]:
            student["added_on"] = str(student["added_on"])

        return student

    except Exception as e:
        print("Error finding student:", e)
        return None

    finally:
        cursor.close()
        connection.close()


def add_student(name, roll_no, age, class_name):
    """Add a student. Returns (True/False, message)."""

    name = name.strip()
    roll_no = roll_no.strip()

    if name == "" or roll_no == "":
        return False, "Please enter both the name and the roll number."

    try:
        age = int(age)
    except (ValueError, TypeError):
        return False, "Please enter a valid age."

    if find_student(roll_no) is not None:
        return False, "Roll number " + roll_no + " is already used."

    connection = get_connection()

    if connection is None:
        return False, "Could not connect to the database."

    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO students (roll_no, name, age, class_name)
            VALUES (%s, %s, %s, %s)
        """, (roll_no, name, age, class_name))

        connection.commit()

        return True, name + " was added."

    except Exception as e:
        connection.rollback()
        print("Error adding student:", e)
        return False, "Could not add student. " + str(e)

    finally:
        cursor.close()
        connection.close()


def search_students(query):
    """Search students by name or roll number."""

    query = query.strip()

    if query == "":
        return load_students()

    connection = get_connection()

    if connection is None:
        return []

    cursor = connection.cursor(dictionary=True)

    try:
        search = "%" + query + "%"

        cursor.execute("""
            SELECT roll_no, name, age, class_name, added_on
            FROM students
            WHERE name LIKE %s OR roll_no LIKE %s
            ORDER BY student_id
        """, (search, search))

        students = cursor.fetchall()

        for student in students:
            if student["added_on"]:
                student["added_on"] = str(student["added_on"])

        return students

    except Exception as e:
        print("Error searching students:", e)
        return []

    finally:
        cursor.close()
        connection.close()


def update_student(roll_no, name, age, class_name):
    """Update student details."""

    connection = get_connection()

    if connection is None:
        return False

    cursor = connection.cursor()

    try:
        cursor.execute("""
            UPDATE students
            SET name = %s, age = %s, class_name = %s
            WHERE roll_no = %s
        """, (name.strip(), int(age), class_name, roll_no))

        connection.commit()

        return cursor.rowcount > 0

    except Exception as e:
        connection.rollback()
        print("Error updating student:", e)
        return False

    finally:
        cursor.close()
        connection.close()


def delete_student(roll_no):
    """Delete a student from MySQL."""

    connection = get_connection()

    if connection is None:
        return

    cursor = connection.cursor()

    try:
        cursor.execute("""
            DELETE FROM students
            WHERE roll_no = %s
        """, (roll_no,))

        connection.commit()

    except Exception as e:
        connection.rollback()
        print("Error deleting student:", e)

    finally:
        cursor.close()
        connection.close()


def recent_students(count=5):
    """Return newest students first."""

    connection = get_connection()

    if connection is None:
        return []

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT roll_no, name, age, class_name, added_on
            FROM students
            ORDER BY added_on DESC, student_id DESC
            LIMIT %s
        """, (count,))

        students = cursor.fetchall()

        for student in students:
            if student["added_on"]:
                student["added_on"] = str(student["added_on"])

        return students

    except Exception as e:
        print("Error getting recent students:", e)
        return []

    finally:
        cursor.close()
        connection.close()
