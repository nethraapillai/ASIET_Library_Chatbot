
import os
import pandas as pd
import pymysql

# STEP 1: CONNECT TO MYSQL
conn = pymysql.connect(
    host="localhost",
    user="root",
    password="password",
    database="asiet_library"
)

cursor = conn.cursor()

# STEP 2: FIND EXCEL FILES
folder = "data"

if not os.path.exists(folder):
    print("Error: data folder not found!")
    exit()

files = [f for f in os.listdir(folder)
         if f.endswith(".xlsx")]

print("Excel files found:", len(files))

if len(files) != 12:
    print("Warning: Expected 12 Excel files.")

# STEP 3: PREVENT DUPLICATE IMPORT
cursor.execute("SELECT COUNT(*) FROM books")
count = cursor.fetchone()[0]

if count > 0:
    print("Books table is not empty.")
    print("Import stopped to prevent duplicates.")
    conn.close()
    exit()

# STEP 4: IMPORT BOOKS
total = 0

for filename in files:

    filepath = os.path.join(folder, filename)

    df = pd.read_excel(
        filepath,
        sheet_name="Recommended Books"
    )
    # Automatically detect the subject column
    subject_col = next(
        (col for col in df.columns
        if "subject" in str(col).lower()),
        None
    )

    print("Processing:", filename)
    print("Columns:", df.columns.tolist())
    department = filename.replace(
        "ASIET_", ""
    ).replace("_Books.xlsx", "").replace("_", " ")

    for _, row in df.iterrows():

        cursor.execute("""
            INSERT INTO books
            (book_number, book_title, author_name,
             subject, publisher, edition, isbn,
             book_type, department)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, (
            int(row["Book Number"]),
            str(row["Book Title"]),
            str(row["Author Name"]),
            str(row[subject_col]) if subject_col else "Not specified",
            str(row["Publisher"]),
            str(row["Edition"]),
            str(row["ISBN"]),
            str(row["Book Type"]),
            department
        ))

        total += 1

    print(filename, "imported successfully!")

# STEP 5: SAVE DATA
conn.commit()

print("\nTotal books imported:", total)

cursor.close()
conn.close()
