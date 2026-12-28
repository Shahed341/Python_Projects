import os
import sqlite3
import pandas as pd
# Show every column when printing
pd.set_option("display.max_columns", None)
pd.set_option("display.width", None)

students = pd.read_csv("campus-enrollment-bi/data/raw/students.csv")
courses = pd.read_csv("campus-enrollment-bi/data/raw/courses.csv")
enrollments = pd.read_csv("campus-enrollment-bi/data/raw/enrollments.csv")

# Remove the duplicates form students dataframe
shape_before = students.shape
students = students.drop_duplicates(subset=None, keep='first', inplace=False)
shape_after = students.shape
duplicates_found = shape_before[0] - shape_after[0]
print(f"Removed {duplicates_found} duplicate rows from students dataframe.")

# remove duplicates form courses dataframe
duplicates_count_for_courses = courses.duplicated().sum()
print(f"Found {duplicates_count_for_courses} duplicate rows in courses dataframe.")

# remove duplicates form enrollments dataframe
shape_before_enrollments = enrollments.shape
enrollments = enrollments.drop_duplicates(subset=None, keep='first', inplace=False)
shape_after_enrollments = enrollments.shape
duplicates_found_enrollments = shape_before_enrollments[0] - shape_after_enrollments[0]
print(f"Removed {duplicates_found_enrollments} duplicate rows from enrollments dataframe.")


# Remove repeated students
print("Student count before removing duplicates:", students.shape[0])
removed_duplicates = students.drop_duplicates(subset=["student_id"], keep='first', inplace=False)
print("Student count after removing duplicates:", removed_duplicates.shape[0])

# Remove spaces from column names in students dataframe
# Remove extra spaces from the program values
print("\nprograms before removing:", students["program"].nunique())
students["program"] = students["program"].str.strip()
print("Programs after removing spaces:", students["program"].nunique())

# fix capital letters

# Make the capital letters consistent
students["program"] = students["program"].str.title()
print("Programs after fixing capitals:", students["program"].nunique())

# Replace the short form with the full name
students["program"] = students["program"].replace({"Comp Sci": "Computer Science"})
print("Programs after replacing the short form:", students["program"].nunique())
print("\n")

# Fill the blank student types
students["student_type"] = students["student_type"].fillna("Unknown")
print(students["student_type"].value_counts())


# Privacy
# Remove personal details the analysis doesn't need
students = students.drop(columns=["full_name", "email"])
print(students.columns)


## Clean enrollments dataframe ##
print(enrollments.columns)
print(enrollments.head())


# fix registration dates txt to date
enrollments["registration_date"] = pd.to_datetime(enrollments["registration_date"], format="mixed")
# print(enrollments["registration_date"].head(20))


enrollments["term"] = enrollments["term"].str.title()
enrollments["status"] = enrollments["status"].str.title()

# impossible grades
enrollments.loc[enrollments["grade"] > 100, "grade"] = None

## Set aside enrollments that don't match
good_students = enrollments["student_id"].isin(students["student_id"])
good_courses = enrollments["course_code"].isin(courses["course_code"])

# Save the bad rows with a reason
rejected = enrollments[~(good_students & good_courses)].copy()
rejected["reason"] = "Unknown course"
rejected.loc[~good_students, "reason"] = "Unknown student"

# keep only hte good rows
enrollments = enrollments[good_students & good_courses].copy()

# Check the results
# print(rejected["reason"].value_counts())
# print("Rejected rows:", len(rejected))
# print("Rows left:", len(enrollments))

## Make the term table
terms = pd.DataFrame({
    "term_key": [1, 2, 3, 4, 5, 6],
    "term_name": ["Fall 2023", "Winter 2024", "Fall 2024", "Winter 2025", "Fall 2025", "Winter 2026"],
    "first_day": ["2023-09-06", "2024-01-04", "2024-09-04", "2025-01-06", "2025-09-03", "2026-01-05"]
})

# join the term details to each enrollment
enrollments = enrollments.merge(terms, left_on="term", right_on="term_name", how="left")

# Add the yes no columns
enrollments["is_late"] = (enrollments["registration_date"] > pd.to_datetime(enrollments["first_day"])).astype(int)
enrollments["is_withdrawn"] = (enrollments["status"] == "Withdrawn").astype(int)

# turn dates back into text for database
enrollments["registration_date"] = enrollments["registration_date"].dt.strftime("%Y-%m-%d")

# keep only the columns needed
fact = enrollments[["enrollment_id", "student_id", "course_code", "term_key",
                    "registration_date", "is_late", "is_withdrawn", "grade"]]
rejected = rejected[["enrollment_id", "student_id", "course_code", "reason"]]




### Load everything into a SQLite database
# Open the database and create empty tables
conn = sqlite3.connect("campus.db")
conn.execute("PRAGMA foreign_keys = ON;")
with open("create_tables.sql") as file:
    conn.executescript(file.read())

# Match each database table to its pandas table
tables = {
    "dim_students": students,
    "dim_courses": courses,
    "dim_terms": terms,
    "fact_enrollments": fact,
    "rejected_enrollments": rejected
}

# fill each table and save a clean CSV for power BI
os.makedirs("data/clean", exist_ok=True)
for name, table in tables.items():
    table.to_sqo(name, conn, if_exists="replace", index=False)
    table.to_csv(f"data/clean/{name}.csv", index=False)
    print(f"Loaded {name}: {len(table)} rows")

# 4. Save the changes and close
conn.commit()
conn.close()