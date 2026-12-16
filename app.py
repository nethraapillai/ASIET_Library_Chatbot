import requests
import math
import streamlit as st
import pymysql
from chat import chatbot

@st.cache_data(ttl=86400)
def get_book_cover(title, author):

    try:
        query = f"{title} {author}"

        response = requests.get(
            "https://www.googleapis.com/books/v1/volumes",
            params={"q": query, "maxResults": 5},
            timeout=10
        )

        response.raise_for_status()

        items = response.json().get("items", [])

        if items:
            image_links = (
                items[0].get("volumeInfo", {})
                .get("imageLinks", {})
            )

            cover = (
                image_links.get("thumbnail")
                or image_links.get("smallThumbnail")
            )

            if cover:
                return cover.replace("http://", "https://")

    except Exception:
        pass

    return None

st.set_page_config(
    page_title="ASIET Library",
    page_icon="📚",
    layout="wide"
)

# DATABASE CONNECTION
def get_connection():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="password",
        database="asiet_library"
    )

# CUSTOM CSS

st.markdown("""
<style>
.stApp {
    background: #071A14;
    color: #F5F0E5;
}

header[data-testid="stHeader"] {
    background: transparent;
}

section[data-testid="stSidebar"] {
    background: #10291F;
    border-right: 1px solid #B99B56;
}

.hero {
    background:
        linear-gradient(90deg, rgba(4,22,15,.97),
        rgba(10,45,31,.72)),
        url("https://images.unsplash.com/photo-1507842217343-583bb7270b66");
    background-size: cover;
    background-position: center;
    padding: 55px 40px;
    border: 1px solid #C6A45A;
    border-radius: 20px;
    margin-bottom: 30px;
}

.hero h1 {
    color: #E8CA83;
    font-family: Georgia, serif;
    font-size: 44px;
}

.hero h3 {
    color: #F5E6BD;
    font-family: Georgia, serif;
}

.hero p {
    color: #E7E2D6;
}

div[data-testid="stMetric"] {
    background: #153629;
    padding: 20px;
    border: 1px solid #B99B56;
    border-radius: 14px;
}

.book-card {
    background: linear-gradient(145deg,#193B2D,#10291F);
    border: 1px solid #B99B56;
    border-radius: 15px;
    padding: 15px;
    height: 100%;
}

.book-card h4 {
    color: #E8CA83;
    font-family: Georgia, serif;
}

.book-card p {
    color: #E8E3D9;
    font-size: 13px;
}

.stButton button {
    background: #C6A45A;
    color: #102319;
    border-radius: 10px;
    border: none;
    font-weight: bold;
}

input, div[data-baseweb="select"] {
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)


# HEADER
st.markdown("""
<div class="hero">
    <h1>📚 ASIET LIBRARY</h1>
    <h3>Discover. Explore. Learn.</h3>
    <p>Your intelligent academic book discovery portal.</p>
</div>
""", unsafe_allow_html=True)

# DATABASE DATA
conn = get_connection()
cursor = conn.cursor()

cursor.execute("SELECT COUNT(*) FROM books")
total_books = cursor.fetchone()[0]

cursor.execute(
    "SELECT COUNT(DISTINCT department) FROM books"
)
total_departments = cursor.fetchone()[0]

cursor.execute(
    "SELECT DISTINCT department FROM books ORDER BY department"
)
departments = [row[0] for row in cursor.fetchall()]

# DASHBOARD METRICS
col1, col2 = st.columns(2)

col1.metric("📚 Recommended Books", total_books)
col2.metric("🏛️ Departments", total_departments)

st.divider()

# NAVIGATION TABS
explore_tab, chatbot_tab = st.tabs([
    "📖 Explore Books",
    "🤖 AI Library Assistant"
])

# EXPLORE BOOKS
with explore_tab:

    st.subheader("Explore Our Book Collection")

    selected_department = st.selectbox(
        "Choose Department",
        ["All Departments"] + departments
    )

    search = st.text_input(
        "🔍 Search by book title or author",
        placeholder="Enter a book name or author..."
    )

    query = """
    SELECT book_title, author_name, subject,
           publisher, department
    FROM books
    WHERE 1=1
    """
    params = []

    if selected_department != "All Departments":
        query += " AND department = %s"
        params.append(selected_department)

    if search:
        query += " AND (book_title LIKE %s OR author_name LIKE %s)"
        params.extend(["%" + search + "%", "%" + search + "%"])

    query += " ORDER BY book_title"

    cursor.execute(query, params)
    results = cursor.fetchall()

    
# BOOK COLLECTION DISPLAY

page_size = 24

total_books_found = len(results)

total_pages = max(
    1, math.ceil(total_books_found / page_size)
)

st.write(f"### Found {total_books_found} books")

page = st.selectbox(
    "Select page",
    range(1, total_pages + 1)
)

start = (page - 1) * page_size
visible_books = results[start:start + page_size]

# DISPLAY BOOK CARDS
for i in range(0, len(visible_books), 3):

    columns = st.columns(3)

    for j, col in enumerate(columns):

        index = i + j

        if index >= len(visible_books):
            continue

        book = visible_books[index]

        title, author, subject, publisher, department = book

        with col:

            with st.container(border=True):

                cover = get_book_cover(title, author)

                if cover:
                    st.image(
                        cover,
                        use_container_width=True
                    )
                else:
                    st.markdown("""
                    <div style="
                        height:220px;
                        background:linear-gradient(145deg,#183E2D,#071A14);
                        border:1px solid #C6A45A;
                        border-radius:10px;
                        display:flex;
                        align-items:center;
                        justify-content:center;
                        color:#E8CA83;
                        font-family:Georgia,serif;
                        text-align:center;
                        padding:15px;">
                        <h2>📚<br>ASIET<br>LIBRARY</h2>
                    </div>
                    """, unsafe_allow_html=True)

                st.markdown(
                    f"<h4 style='color:#E8CA83'>{title}</h4>",
                    unsafe_allow_html=True
                )

                st.caption(f"Author: {author}")
                st.caption(f"Subject: {subject}")
                st.caption(f"Publisher: {publisher}")
                st.caption(f"Department: {department}")


    for book in results:

        title, author, subject, publisher, department = book

        with st.container(border=True):
            st.markdown(f"### 📕 {title}")
            st.write("**Author:**", author)
            st.write("**Subject:**", subject)
            st.write("**Publisher:**", publisher)
            st.write("**Department:**", department)

# AI CHATBOT
with chatbot_tab:

    st.subheader("🤖 ASIET AI Library Assistant")

    st.write(
        "Ask me about recommended books, authors, "
        "subjects and departments."
    )

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    question = st.chat_input(
        "Ask something about the library..."
    )

    if question:

        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.write(question)

        with st.chat_message("assistant"):

            with st.spinner("Searching the library..."):
                try:
                    answer = chatbot(question)
                except Exception as e:
                    answer = f"Sorry, something went wrong: {e}"

            st.write(answer)

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })

cursor.close()
conn.close()
