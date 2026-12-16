
import os
import pandas as pd
import chromadb
import ollama
import pymysql

# STEP 1: CONNECT TO MYSQL
conn = pymysql.connect(
    host="localhost",
    user="root",
    password="password",
    database="asiet_library"
)

cursor = conn.cursor()

# STEP 2: GET BOOK DATA
cursor.execute("""
SELECT book_title, author_name, subject,
       publisher, department
FROM books
""")

books = cursor.fetchall()

# STEP 3: CREATE CHROMA DATABASE
client = chromadb.PersistentClient(
    path="./chroma_db"
)

collection = client.get_or_create_collection(
    name="asiet_books"
)

# STEP 4: CREATE EMBEDDINGS
documents = []
ids = []
metadatas = []

for i, book in enumerate(books):

    title, author, subject, publisher, department = book

    text = f"""
    Book: {title}
    Author: {author}
    Subject: {subject}
    Publisher: {publisher}
    Department: {department}
    """

    documents.append(text)
    ids.append(str(i))

    metadatas.append({
        "title": str(title),
        "author": str(author),
        "department": str(department)
    })

# STEP 5: GENERATE VECTORS
embeddings = []

for document in documents:

    response = ollama.embeddings(
        model="nomic-embed-text",
        prompt=document
    )

    embeddings.append(response["embedding"])

# STEP 6: STORE IN CHROMADB
collection.upsert(
    ids=ids,
    documents=documents,
    embeddings=embeddings,
    metadatas=metadatas
)

print("Successfully indexed", len(documents), "books!")

cursor.close()
conn.close()

def search_books(question):

    response = ollama.embeddings(
        model="nomic-embed-text",
        prompt=question
    )

    results = collection.query(
        query_embeddings=[response["embedding"]],
        n_results=5
    )

    return results["documents"][0]
