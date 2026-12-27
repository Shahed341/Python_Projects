import pandas as pd

students = pd.read_csv("campus-enrollment-bi/data/raw/students.csv")
courses = pd.read_csv("campus-enrollment-bi/data/raw/courses.csv")
enrollments = pd.read_csv("campus-enrollment-bi/data/raw/enrollments.csv")

## Print the heads
# print(students.head())
# print(courses.head())
# print(enrollments.head())

## Explore the shapes of the dataframes
# print(students.shape)
# print(courses.shape)
# print(enrollments.shape)

## Count the sum of empty values in each dataframe
empty_students = students.isna().sum()
empty_courses = courses.isna().sum()
empty_enrollments = enrollments.isna().sum()

# print("empty_students{}\nempty_courses{}\nempty_enrollments{}".format(empty_students, empty_courses, empty_enrollments))


## count the duplicates in each dataframe
duplicates_students = students.duplicated().sum()
duplicates_courses = courses.duplicated().sum()
duplicates_enrollments = enrollments.duplicated().sum()

duplicates = pd.Series({
    "students": duplicates_students,
    "courses": duplicates_courses,
    "enrollments": duplicates_enrollments
})

# print("Duplicate rows:")
# print(duplicates)


# list the unique values in each dataframe
unique_students = students.nunique()
unique_courses = courses.nunique()
unique_enrollments = enrollments.nunique()

# print("Unique values in each dataframe:")
# print("Students: {}\n\nCourses: {}\n\nEnrollments: {}".format(unique_students, unique_courses, unique_enrollments))

# print("first 20 registration_date headers", enrollments["registration_date"].head(20))

# fix reg text to date
enrollments["registration_date"] = pd.to_datetime(enrollments["registration_date"], format="mixed")
# print("first 20 registration_date headers after fix", enrollments["registration_date"].head(20))

