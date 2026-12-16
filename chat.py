
import ollama
import chromadb

# CONNECT TO CHROMADB
client = chromadb.PersistentClient(path="./chroma_db")

collection = client.get_collection(name="asiet_books")


# SEARCH RELEVANT BOOKS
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


# GENERATE CHATBOT RESPONSE
def chatbot(question):

    books = search_books(question)

    context = "\n\n".join(books)

    prompt = f"""
    You are the ASIET Library Assistant.

    Answer questions using only the following book information.

    BOOK INFORMATION:
    {context}

    USER QUESTION:
    {question}

    Instructions:
    - Give clear and helpful answers.
    - Mention book title, author and department.
    - If information is unavailable, say so honestly.
    - Never invent book details.
    """

    response = ollama.chat(
        model="llama3.2:3b",
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    return response["message"]["content"]


# CHAT INTERFACE

if __name__ == "__main__":

    print("\n===================================")
    print("       ASIET LIBRARY CHATBOT")
    print("===================================")
    print("Type 'exit' to close the chatbot.\n")

    while True:

        question = input("You: ")

        if question.lower() == "exit":
            print("Thank you for using ASIET Library Chatbot!")
            break

        answer = chatbot(question)

        print("\nASIET Bot:", answer)
        print()
