
import streamlit as st
import requests
import uuid
from datetime import datetime

# ---------------- CONFIGURATION ----------------

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="DocuMind AI",
    page_icon="🟣",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- SESSION STATE ----------------

if "chats" not in st.session_state:
    chat_id = str(uuid.uuid4())
    st.session_state.chats = {
        chat_id: {
            "title": "New Chat",
            "messages": [],
            "created": datetime.now().strftime("%d %b %Y")
        }
    }
    st.session_state.active_chat = chat_id

if "active_pdf_path" not in st.session_state:
    st.session_state.active_pdf_path = "uploaded_pdfs/Company_Policy.pdf"

if "active_pdf_name" not in st.session_state:
    st.session_state.active_pdf_name = "Company_Policy.pdf"

if "page" not in st.session_state:
    st.session_state.page = "Chat"


# ---------------- FUNCTIONS ----------------

def create_new_chat():
    chat_id = str(uuid.uuid4())

    st.session_state.chats[chat_id] = {
        "title": "New Chat",
        "messages": [],
        "created": datetime.now().strftime("%d %b %Y")
    }

    st.session_state.active_chat = chat_id
    st.session_state.page = "Chat"


def ask_ai(question):
    try:
        response = requests.post(
            f"{API_URL}/ask",
            json={"question": question},
            timeout=300
        )

        if response.status_code == 200:
            return response.json().get(
                "answer",
                "No answer received."
            )

        return "Error: " + response.text

    except requests.exceptions.RequestException:
        return "Backend server is not running."


def send_question(question):
    if not question.strip():
        return

    chat = st.session_state.chats[
        st.session_state.active_chat
    ]

    chat["messages"].append({
        "role": "user",
        "content": question
    })

    if chat["title"] == "New Chat":
        chat["title"] = question[:35]

    with st.spinner("DocuMind AI is thinking..."):
        answer = ask_ai(question)

    chat["messages"].append({
        "role": "assistant",
        "content": answer
    })


def upload_pdf(uploaded_file):
    try:
        files = {
            "file": (
                uploaded_file.name,
                uploaded_file.getvalue(),
                "application/pdf"
            )
        }

        response = requests.post(
            f"{API_URL}/upload",
            files=files,
            timeout=120
        )

        if response.status_code == 200:
            result = response.json()

            st.session_state.active_pdf_path = result["pdf_path"]
            st.session_state.active_pdf_name = result["filename"]

            return True, "PDF uploaded successfully!"

        return False, response.text

    except requests.exceptions.RequestException:
        return False, "Backend server is not running."


def navigate(page):
    st.session_state.page = page
    st.rerun()


# ---------------- PROFESSIONAL DESIGN ----------------

st.markdown("""
<style>

.stApp {
    background:
        radial-gradient(
            ellipse at 50% 15%,
            rgba(93, 65, 170, 0.18),
            transparent 55%
        ),
        #090B14;
    color: #F1F5F9;
}

.block-container {
    max-width: 1250px;
    padding-top: 2rem;
    padding-bottom: 4rem;
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stSidebar"] {
    background: #101321;
    border-right: 1px solid #292D40;
}

[data-testid="stSidebar"] .block-container {
    padding-top: 2rem;
}

[data-testid="stSidebar"] h1 {
    font-size: 25px;
}

[data-testid="stSidebar"] .stButton button {
    background: transparent;
    border: 1px solid transparent;
    color: #D8DCEC;
    text-align: left;
    border-radius: 10px;
    min-height: 42px;
}

[data-testid="stSidebar"] .stButton button:hover {
    background: #20243A;
    border-color: #514879;
    color: white;
}

.stButton button {
    background: #191D30;
    color: #F1F5F9;
    border: 1px solid #343A54;
    border-radius: 12px;
    min-height: 44px;
    transition: 0.2s ease;
}

.stButton button:hover {
    background: #6841C8;
    color: white;
    border-color: #A78BFA;
}

.hero {
    text-align: center;
    padding-top: 75px;
    padding-bottom: 35px;
}

.hero h1 {
    font-size: 43px;
    font-weight: 750;
    background: linear-gradient(
        90deg,
        #FFFFFF,
        #C4A8FF,
        #9274FF
    );
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.hero p {
    color: #A8B0C8;
    font-size: 16px;
    margin-top: 12px;
}

.info-strip {
    background: #151A2C;
    border: 1px solid #343957;
    border-radius: 14px;
    padding: 16px;
    text-align: center;
    color: #D8DCEC;
    margin-bottom: 18px;
}

[data-testid="stForm"] {
    background: linear-gradient(
        135deg,
        #191D34,
        #111626
    );
    border: 1px solid #514B7B;
    border-radius: 20px;
    padding: 16px;
}

[data-testid="stTextInput"] input {
    background: #101525;
    color: white;
    border: 1px solid #454B6A;
    border-radius: 12px;
    min-height: 48px;
}

[data-testid="stChatInput"] {
    background: #171B2B;
    border: 1px solid #514879;
    border-radius: 18px;
}

[data-testid="stChatMessage"] {
    background: #14192A;
    border: 1px solid #292F46;
    border-radius: 15px;
    padding: 15px;
    margin-bottom: 12px;
}

.quick-title {
    font-size: 24px;
    font-weight: 700;
    color: #F8FAFC;
    margin-top: 35px;
    margin-bottom: 18px;
}

.feature-card {
    background: #151A2C;
    border: 1px solid #343957;
    border-radius: 14px;
    padding: 17px;
    text-align: center;
    color: #E2E8F0;
}

.page-subtitle {
    color: #A8B0C8;
    font-size: 15px;
}

hr {
    border-color: #292D40;
}

h1, h2, h3 {
    color: #F8FAFC;
}

</style>
""", unsafe_allow_html=True)


# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.markdown("# 🟣 DocuMind AI")
    st.caption("Your Intelligent Document Assistant")

    st.divider()

    if st.button("＋  New Chat", use_container_width=True):
        create_new_chat()
        st.rerun()

    search = st.text_input(
        "🔎 Search History",
        placeholder="Search conversations..."
    )

    st.divider()

    st.markdown("### WORKSPACE")

    if st.button("💬  Chat", use_container_width=True):
        navigate("Chat")

    if st.button("📤  Upload PDF", use_container_width=True):
        navigate("Upload")

    if st.button("📑  Summarize PDF", use_container_width=True):
        navigate("Summarize")

    if st.button("⚖️  Compare PDFs", use_container_width=True):
        navigate("Compare")

    st.divider()

    st.markdown("### CHAT HISTORY")

    chats = list(st.session_state.chats.items())
    chats.reverse()

    filtered_chats = [
        (chat_id, chat)
        for chat_id, chat in chats
        if search.lower() in chat["title"].lower()
    ]

    if not filtered_chats:
        st.caption("No conversations found.")

    for chat_id, chat in filtered_chats:

        if st.button(
            "💬  " + chat["title"],
            key="history_" + chat_id,
            use_container_width=True
        ):
            st.session_state.active_chat = chat_id
            st.session_state.page = "Chat"
            st.rerun()

    st.divider()

    st.markdown("### CURRENT DOCUMENT")

    st.caption("📄 " + st.session_state.active_pdf_name)

    if st.button("⚙️  Settings", use_container_width=True):
        navigate("Settings")


# ---------------- CHAT PAGE ----------------

if st.session_state.page == "Chat":

    chat = st.session_state.chats[
        st.session_state.active_chat
    ]

    messages = chat["messages"]

    if len(messages) == 0:

        st.markdown("""
        <div class="hero">
            <h1>What's on your mind today?</h1>
            <p>
                Your AI-powered workspace for intelligent PDF analysis.
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="info-strip">
            🤖 Ollama AI &nbsp;&nbsp;&nbsp;
            📄 Document Assistant &nbsp;&nbsp;&nbsp;
            ✨ RAG-powered Assistant
        </div>
        """, unsafe_allow_html=True)

        with st.form("center_chat_form", clear_on_submit=True):

            question = st.text_input(
                "Message DocuMind AI",
                placeholder="Ask anything about your PDF...",
                label_visibility="collapsed"
            )

            send = st.form_submit_button(
                "➤  Send Message",
                use_container_width=True
            )

        if send:

            if question.strip():
                send_question(question)
                st.rerun()

            else:
                st.warning("Please enter a question.")

        st.markdown(
            '<div class="quick-title">✨ Quick Actions</div>',
            unsafe_allow_html=True
        )

        c1, c2, c3, c4 = st.columns(4)

        with c1:
            if st.button("📤 Upload PDF", use_container_width=True):
                navigate("Upload")

        with c2:
            if st.button("💬 Ask PDF", use_container_width=True):
                st.info("Type your question in the Chat Box above.")

        with c3:
            if st.button("📑 Summarize", use_container_width=True):
                navigate("Summarize")

        with c4:
            if st.button("⚖️ Compare", use_container_width=True):
                navigate("Compare")

    else:

        st.markdown("### 💬 " + chat["title"])

        for message in messages:

            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        prompt = st.chat_input("Message DocuMind AI...")

        if prompt:
            send_question(prompt)
            st.rerun()


# ---------------- UPLOAD PAGE ----------------

elif st.session_state.page == "Upload":

    st.title("📤 Upload PDF")

    st.markdown(
        '<p class="page-subtitle">Upload your document to DocuMind AI.</p>',
        unsafe_allow_html=True
    )

    uploaded_file = st.file_uploader(
        "Select your PDF document",
        type=["pdf"]
    )

    if uploaded_file:

        st.info("Selected file: " + uploaded_file.name)

        if st.button("📤 Upload Document", use_container_width=True):

            success, message = upload_pdf(uploaded_file)

            if success:
                st.success(message)
                st.write("Active PDF:", st.session_state.active_pdf_name)
            else:
                st.error(message)


# ---------------- SUMMARIZE PAGE ----------------

elif st.session_state.page == "Summarize":

    st.title("📑 Summarize PDF")

    st.markdown(
        '<p class="page-subtitle">Generate an AI summary of your document.</p>',
        unsafe_allow_html=True
    )

    pdf_path = st.text_input(
        "PDF Path",
        value=st.session_state.active_pdf_path
    )

    if st.button("✨ Generate Summary", use_container_width=True):

        try:

            with st.spinner("Generating summary..."):

                response = requests.post(
                    f"{API_URL}/summarize",
                    json={"pdf_path": pdf_path},
                    timeout=300
                )

            if response.status_code == 200:
                st.success("Summary generated!")
                st.markdown("### Document Summary")
                st.write(response.json()["summary"])

            else:
                st.error(response.text)

        except requests.exceptions.RequestException:
            st.error("Backend server is not running.")


# ---------------- COMPARE PAGE ----------------

elif st.session_state.page == "Compare":

    st.title("⚖️ Compare PDF Documents")

    st.markdown(
        '<p class="page-subtitle">Compare two documents using AI.</p>',
        unsafe_allow_html=True
    )

    pdf1 = st.text_input(
        "First PDF",
        value=st.session_state.active_pdf_path
    )

    pdf2 = st.text_input(
        "Second PDF",
        value="uploaded_pdfs/Employee_Policy.pdf"
    )

    if st.button("⚖️ Compare Documents", use_container_width=True):

        try:

            with st.spinner("Comparing documents..."):

                response = requests.post(
                    f"{API_URL}/compare",
                    json={
                        "pdf_path_1": pdf1,
                        "pdf_path_2": pdf2
                    },
                    timeout=300
                )

            if response.status_code == 200:
                st.success("Comparison completed!")
                st.markdown("### Comparison Result")
                st.write(response.json()["comparison"])

            else:
                st.error(response.text)

        except requests.exceptions.RequestException:
            st.error("Backend server is not running.")


# ---------------- SETTINGS PAGE ----------------

elif st.session_state.page == "Settings":

    st.title("⚙️ Settings")

    st.markdown("### AI Configuration")

    st.markdown("""
    <div class="feature-card">
        <h3>🤖 AI Model</h3>
        <p>llama3.2</p>
        <h3>🧠 Embedding Model</h3>
        <p>nomic-embed-text</p>
        <h3>⚡ AI Platform</h3>
        <p>Ollama</p>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown("### Current Document")
    st.write("📄", st.session_state.active_pdf_name)
