-- Delete old tables first, so the script can run again
DROP TABLE IF EXISTS fact_enrollment;
DROP TABLE IF EXISTS rejected_enrollment;
DROP TABLE IF EXISTS dim_student;
DROP TABLE IF EXISTS dim_course;
DROP TABLE IF EXISTS dim_term;

-- One row per student
CREATE TABLE dim_student (
    student_id   TEXT PRIMARY KEY,
    program      TEXT NOT NULL,
    student_type TEXT NOT NULL,
    start_term   TEXT NOT NULL
);

-- One row per course
CREATE TABLE dim_course (
    course_code TEXT PRIMARY KEY,
    title       TEXT NOT NULL,
    department  TEXT NOT NULL,
    credits     INTEGER NOT NULL,     -- this comma is probably missing
    capacity    INTEGER NOT NULL      -- last column, so no comma
);

-- One row per term
CREATE TABLE dim_term (
    term_key   INTEGER PRIMARY KEY,
    term_name  TEXT NOT NULL,
    first_day  DATE NOT NULL
);

-- one row per student-course-term combination
CREATE TABLE fact_enrollment (
    enrollment_id     TEXT PRIMARY KEY,
    student_id        TEXT NOT NULL REFERENCES dim_student(student_id),
    course_code       TEXT NOT NULL REFERENCES dim_course(course_code),
    term_key          INTEGER NOT NULL REFERENCES dim_term(term_key),
    registration_date TEXT NOT NULL,
    is_late           INTEGER NOT NULL CHECK (is_late IN (0, 1)),
    is_withdrawn      INTEGER NOT NULL CHECK (is_withdrawn IN (0, 1)),
    grade             INTEGER CHECK (grade BETWEEN 0 AND 100)
);

-- Rows that could not be loaded 
CREATE TABLE rejected_enrollment (
    enrollment_id INTEGER,
    student_id    TEXT ,
    course_code   TEXT ,
    reason        TEXT NOT NULL
);