
import uuid
import html
import requests

from fastapi import FastAPI, Form, UploadFile, File
from fastapi.responses import HTMLResponse, RedirectResponse

app = FastAPI(title="DocuMind AI Frontend")

API_URL = "http://127.0.0.1:8000"

chats = {}

active_pdf = {
    "name": "Company_Policy.pdf",
    "path": "uploaded_pdfs/Company_Policy.pdf"
}


def new_chat():
    chat_id = str(uuid.uuid4())

    chats[chat_id] = {
        "title": "New Chat",
        "messages": []
    }

    return chat_id


def get_chat(chat_id):
    if not chat_id or chat_id not in chats:
        chat_id = new_chat()

    return chat_id, chats[chat_id]


def esc(value):
    return html.escape(str(value), quote=True)


def page_html(page="Chat", chat_id=None, result="", error=""):

    chat_id, chat = get_chat(chat_id)

    history_items = []

    for saved_id, saved_chat in reversed(list(chats.items())):

        title = esc(saved_chat["title"][:32])

        active_class = " active" if saved_id == chat_id else ""

        history_items.append(
            f'<a class="history-link{active_class}" '
            f'href="/?page=Chat&amp;chat_id={esc(saved_id)}">'
            f'💬 {title}</a>'
        )

    history_html = "".join(history_items)

    if not history_html:
        history_html = '<p class="muted">No conversations yet.</p>'

    messages_html = ""

    for message in chat["messages"]:

        role = message["role"]

        label = "You" if role == "user" else "DocuMind AI"

        messages_html += f"""
        <div class="message {role}">
            <div class="message-label">{label}</div>
            <div class="message-text">{esc(message["content"])}</div>
        </div>
        """

    if page == "Chat":

        if not chat["messages"]:

            page_content = f"""
            <section class="welcome">
                <h1>What's on your mind today?</h1>
                <p>Your AI-powered workspace for intelligent PDF analysis.</p>
            </section>

            <div class="info-strip">
                <span>◉ Ollama AI</span>
                <span>▤ Document Assistant</span>
                <span>✨ RAG-powered Assistant</span>
            </div>

            <form class="composer" action="/ask" method="post">

                <input type="hidden" name="chat_id"
                       value="{esc(chat_id)}">

                <input
                    class="question-input"
                    type="text"
                    name="question"
                    placeholder="Ask anything about your PDF..."
                    required
                >

                <button class="send-button" type="submit">
                    ➤ Send Message
                </button>

            </form>

            <h2 class="quick-heading">✨ Quick Actions</h2>

            <div class="quick-actions">

                <a class="quick-action"
                   href="/?page=Upload&amp;chat_id={esc(chat_id)}">
                   📤 Upload PDF
                </a>

                <a class="quick-action"
                   href="/?page=Chat&amp;chat_id={esc(chat_id)}">
                   💬 Ask PDF
                </a>

                <a class="quick-action"
                   href="/?page=Summarize&amp;chat_id={esc(chat_id)}">
                   📑 Summarize
                </a>

                <a class="quick-action"
                   href="/?page=Compare&amp;chat_id={esc(chat_id)}">
                   ⚖️ Compare
                </a>

            </div>
            """

        else:

            page_content = f"""
            <div class="conversation-title">
                💬 {esc(chat["title"])}
            </div>

            <div class="conversation">
                {messages_html}
            </div>

            <form class="composer active-composer"
                  action="/ask" method="post">

                <input type="hidden" name="chat_id"
                       value="{esc(chat_id)}">

                <input class="question-input"
                       type="text"
                       name="question"
                       placeholder="Message DocuMind AI..."
                       required>

                <button class="send-button" type="submit">
                    ➤ Send
                </button>

            </form>
            """

    elif page == "Upload":

        page_content = f"""
        <div class="page-heading">
            <h1>📤 Upload PDF</h1>
            <p>Choose a PDF document to add to your workspace.</p>
        </div>

        <form class="tool-panel"
              action="/upload"
              method="post"
              enctype="multipart/form-data">

            <input type="hidden" name="chat_id"
                   value="{esc(chat_id)}">

            <label class="field-label">
                Select your PDF document
            </label>

            <input class="file-input"
                   type="file"
                   name="file"
                   accept=".pdf"
                   required>

            <button class="send-button" type="submit">
                Upload Document
            </button>

        </form>
        """

    elif page == "Summarize":

        page_content = f"""
        <div class="page-heading">
            <h1>📑 Summarize PDF</h1>
            <p>Generate a clear summary of your document.</p>
        </div>

        <form class="tool-panel"
              action="/summarize"
              method="post">

            <input type="hidden" name="chat_id"
                   value="{esc(chat_id)}">

            <label class="field-label">PDF path</label>

            <input class="tool-input"
                   type="text"
                   name="pdf_path"
                   value="{esc(active_pdf['path'])}"
                   required>

            <button class="send-button" type="submit">
                ✨ Generate Summary
            </button>

        </form>
        """

    elif page == "Compare":

        page_content = f"""
        <div class="page-heading">
            <h1>⚖️ Compare PDFs</h1>
            <p>Compare two PDF documents.</p>
        </div>

        <form class="tool-panel"
              action="/compare"
              method="post">

            <input type="hidden" name="chat_id"
                   value="{esc(chat_id)}">

            <label class="field-label">First PDF path</label>

            <input class="tool-input"
                   type="text"
                   name="pdf_path_1"
                   value="{esc(active_pdf['path'])}"
                   required>

            <label class="field-label">Second PDF path</label>

            <input class="tool-input"
                   type="text"
                   name="pdf_path_2"
                   value="uploaded_pdfs/Employee_Policy.pdf"
                   required>

            <button class="send-button" type="submit">
                ⚖️ Compare Documents
            </button>

        </form>
        """

    else:

        page_content = """
        <div class="page-heading">
            <h1>⚙️ Settings</h1>
            <p>AI configuration for DocuMind.</p>
        </div>

        <div class="tool-panel">
            <p>AI Model: llama3.2</p>
            <p>Embedding: nomic-embed-text</p>
            <p>Platform: Ollama</p>
            <p>Vector Database: ChromaDB</p>
        </div>
        """

    result_html = ""

    if result:
        result_html = f"""
        <section class="result-panel">
            <h3>Result</h3>
            <p>{esc(result)}</p>
        </section>
        """

    error_html = ""

    if error:
        error_html = f"""
        <section class="error-panel">
            {esc(error)}
        </section>
        """

    return HTMLResponse(f"""
    <!DOCTYPE html>
    <html lang="en">

    <head>
        <meta charset="UTF-8">
        <meta name="viewport"
              content="width=device-width, initial-scale=1">

        <title>DocuMind AI</title>

        <style>

        * {{
            box-sizing: border-box;
        }}

        body {{
            margin: 0;
            background: #080B14;
            color: #F1F5F9;
            font-family: "Segoe UI", Arial, sans-serif;
        }}

        .app-layout {{
            display: flex;
            min-height: 100vh;
        }}

        .sidebar {{
            width: 326px;
            flex: 0 0 326px;
            min-height: 100vh;
            padding: 96px 26px 24px;
            background: #101321;
            border-right: 1px solid #303448;
            display: flex;
            flex-direction: column;
        }}

        .brand {{
            display: flex;
            align-items: center;
            gap: 12px;
        }}

        .brand-mark {{
            width: 26px;
            height: 26px;
            border-radius: 50%;
            background: linear-gradient(
                135deg,#BFA2FF,#7148C8
            );
        }}

        .brand-name {{
            font-size: 23px;
            font-weight: 750;
        }}

        .tagline {{
            margin-top: 20px;
            color: #9CA3B8;
            font-size: 14px;
        }}

        .rule {{
            border: 0;
            border-top: 1px solid #303448;
            margin: 54px 0 48px;
        }}

        .sidebar a {{
            text-decoration: none;
        }}

        .side-button {{
            display: block;
            color: #E5E7F0;
            text-align: center;
            padding: 13px 12px;
            border-radius: 9px;
            font-size: 14px;
            margin-bottom: 7px;
        }}

        .side-button:hover,
        .history-link:hover {{
            background: #20243A;
            color: white;
        }}

        .search-label {{
            font-size: 14px;
            margin-bottom: 8px;
        }}

        .search-input {{
            width: 100%;
            padding: 12px;
            border-radius: 9px;
            color: white;
            background: #111525;
            border: 1px solid #41465F;
            outline: none;
        }}

        .sidebar-rule {{
            border: 0;
            border-top: 1px solid #303448;
            margin: 52px 0 66px;
        }}

        .side-heading {{
            font-size: 16px;
            margin: 0 0 20px;
        }}

        .history-heading {{
            margin-top: 34px;
        }}

        .history-link {{
            display: block;
            padding: 10px 8px;
            color: #D5DAE8;
            font-size: 13px;
            border-radius: 8px;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }}

        .muted {{
            color: #929AB0;
            font-size: 13px;
        }}

        .document-box {{
            margin-top: auto;
            padding-top: 18px;
            border-top: 1px solid #303448;
        }}

        .document-name {{
            font-size: 13px;
            color: #D8DCEC;
            overflow-wrap: anywhere;
            margin-top: 12px;
        }}

        .main {{
            flex: 1;
            min-width: 0;
            padding: 0 5.2% 50px;
            background:
                radial-gradient(
                    ellipse at 50% 24%,
                    rgba(71,48,125,.13),
                    transparent 48%
                ),
                #080B14;
        }}

        .topbar {{
            height: 86px;
            display: flex;
            justify-content: flex-end;
            align-items: center;
            font-size: 13px;
        }}

        .welcome {{
            text-align: center;
            padding: 76px 0 54px;
        }}

        .welcome h1 {{
            margin: 0;
            font-size: clamp(34px,3.1vw,45px);
            font-weight: 780;
            background: linear-gradient(
                90deg,#F4EFFF,#C7A8FF,#9872F5
            );
            -webkit-background-clip: text;
            background-clip: text;
            color: transparent;
        }}

        .welcome p {{
            color: #A8B0C8;
            margin-top: 24px;
            font-size: 15px;
        }}

        .info-strip {{
            min-height: 63px;
            display: flex;
            align-items: center;
            justify-content: center;
            flex-wrap: wrap;
            gap: 28px;
            background: #171B2D;
            border: 1px solid #343957;
            border-radius: 14px;
            color: #D8DCEC;
            font-size: 14px;
            margin-bottom: 17px;
        }}

        .composer {{
            background: #171B2D;
            border: 1px solid #514879;
            border-radius: 21px;
            padding: 15px 16px;
            display: flex;
            flex-direction: column;
            gap: 16px;
        }}

        .question-input {{
            width: 100%;
            height: 44px;
            border-radius: 10px;
            padding: 0 14px;
            background: #101525;
            border: 1px solid #454B6A;
            color: white;
            font-size: 14px;
            outline: none;
        }}

        .send-button {{
            width: 100%;
            min-height: 43px;
            border-radius: 10px;
            border: 1px solid #454B6A;
            background: #111626;
            color: #F1F5F9;
            font-size: 14px;
            cursor: pointer;
            font-weight: 600;
        }}

        .send-button:hover {{
            background: #6841C8;
            border-color: #A78BFA;
        }}

        .quick-heading {{
            font-size: 25px;
            margin: 46px 0 18px;
        }}

        .quick-actions {{
            display: grid;
            grid-template-columns: repeat(4,minmax(0,1fr));
            gap: 16px;
        }}

        .quick-action {{
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 47px;
            padding: 10px 8px;
            text-align: center;
            border-radius: 13px;
            background: #191D30;
            border: 1px solid #343A54;
            color: #F1F5F9;
            text-decoration: none;
            font-size: 14px;
        }}

        .quick-action:hover {{
            background: #6841C8;
            border-color: #A78BFA;
        }}

        .page-heading {{
            margin: 90px auto 30px;
            max-width: 850px;
        }}

        .page-heading h1 {{
            font-size: 36px;
        }}

        .page-heading p {{
            color: #A8B0C8;
        }}

        .tool-panel {{
            max-width: 850px;
            margin: auto;
            padding: 25px;
            display: flex;
            flex-direction: column;
            gap: 16px;
            background: #171B2D;
            border: 1px solid #45405F;
            border-radius: 18px;
        }}

        .field-label {{
            font-size: 13px;
            color: #C9CEE0;
        }}

        .tool-input,
        .file-input {{
            width: 100%;
            padding: 13px;
            border-radius: 10px;
            background: #101525;
            color: white;
            border: 1px solid #454B6A;
        }}

        .result-panel,
        .error-panel {{
            max-width: 850px;
            margin: 22px auto;
            padding: 20px;
            border-radius: 14px;
            background: #171B2D;
            border: 1px solid #514879;
            line-height: 1.7;
            white-space: pre-wrap;
        }}

        .error-panel {{
            border-color: #A34B58;
            color: #FFB5BC;
        }}

        .conversation {{
            max-width: 900px;
            margin: 25px auto 120px;
        }}

        .conversation-title {{
            max-width: 900px;
            margin: 30px auto;
            font-size: 21px;
            font-weight: 700;
        }}

        .message {{
            padding: 17px 20px;
            margin: 14px 0;
            border: 1px solid #30364F;
            border-radius: 14px;
            background: #14192A;
        }}

        .message-label {{
            font-size: 12px;
            font-weight: 700;
            color: #BFA2FF;
            margin-bottom: 8px;
        }}

        .message-text {{
            white-space: pre-wrap;
            line-height: 1.65;
        }}

        .active-composer {{
            max-width: 900px;
            margin: 0 auto;
        }}

        @media(max-width: 1100px) {{
            .sidebar {{
                width: 280px;
                flex-basis: 280px;
            }}

            .quick-actions {{
                grid-template-columns: repeat(2,1fr);
            }}
        }}

        @media(max-width: 700px) {{
            .app-layout {{
                display: block;
            }}

            .sidebar {{
                width: 100%;
                min-height: auto;
                padding: 25px 20px;
            }}

            .main {{
                padding: 0 18px 35px;
            }}

            .quick-actions {{
                grid-template-columns: 1fr 1fr;
            }}
        }}

        </style>
    </head>

    <body>

    <div class="app-layout">

        <aside class="sidebar">

            <div class="brand">
                <span class="brand-mark"></span>
                <span class="brand-name">DocuMind AI</span>
            </div>

            <p class="tagline">
                Your Intelligent Document Assistant
            </p>

            <hr class="rule">

            <a class="side-button" href="/new">
                ＋ New Chat
            </a>

            <div class="search-label">
                🔎 Search History
            </div>

            <input
                class="search-input"
                id="historySearch"
                type="text"
                placeholder="Search conversations..."
                oninput="filterHistory()"
            >

            <hr class="sidebar-rule">

            <h3 class="side-heading">WORKSPACE</h3>

            <a class="side-button"
               href="/?page=Chat&amp;chat_id={esc(chat_id)}">
               💬 Chat
            </a>

            <a class="side-button"
               href="/?page=Upload&amp;chat_id={esc(chat_id)}">
               📤 Upload PDF
            </a>

            <a class="side-button"
               href="/?page=Summarize&amp;chat_id={esc(chat_id)}">
               📑 Summarize PDF
            </a>

            <a class="side-button"
               href="/?page=Compare&amp;chat_id={esc(chat_id)}">
               ⚖️ Compare PDFs
            </a>

            <hr class="sidebar-rule"
                style="margin:22px 0 24px;">

            <h3 class="side-heading history-heading">
                CHAT HISTORY
            </h3>

            <div id="historyList">
                {history_html}
            </div>

            <div class="document-box">
                <div class="muted">CURRENT DOCUMENT</div>

                <div class="document-name">
                    📄 {esc(active_pdf["name"])}
                </div>

                <a class="side-button"
                   href="/?page=Settings&amp;chat_id={esc(chat_id)}">
                   ⚙️ Settings
                </a>
            </div>

        </aside>

        <main class="main">

            <div class="topbar">Deploy　⋮</div>

            {page_content}

            {result_html}

            {error_html}

        </main>

    </div>

       <script>
        function filterHistory() {{
            const q = document.getElementById(
                'historySearch'
            ).value.toLowerCase();

            document.querySelectorAll('.history-link').forEach(
                function(item) {{
                    item.style.display =
                        item.textContent.toLowerCase().includes(q)
                        ? 'block' : 'none';
                }}
            );
        }}
    </script>

    </body>
    </html>
    """)


@app.get("/", response_class=HTMLResponse)
def home(page: str = "Chat", chat_id: str = None):
    return page_html(page, chat_id)


@app.get("/new")
def create_new_chat():
    chat_id = new_chat()

    return RedirectResponse(
        f"/?page=Chat&chat_id={chat_id}",
        status_code=303
    )


@app.post("/ask", response_class=HTMLResponse)
def ask_question(
    chat_id: str = Form(...),
    question: str = Form(...)
):

    chat_id, chat = get_chat(chat_id)

    question = question.strip()

    if not question:
        return page_html(
            "Chat",
            chat_id,
            error="Please enter a question."
        )

    chat["messages"].append({
        "role": "user",
        "content": question
    })

    if chat["title"] == "New Chat":
        chat["title"] = question[:35]

    try:
        response = requests.post(
            f"{API_URL}/ask",
            json={
                "question": question,
                "pdf_path": active_pdf["path"]
            },
            timeout=300
        )

        response.raise_for_status()

        answer = response.json().get(
            "answer",
            "No answer received."
        )

    except requests.RequestException as exc:
        answer = f"Backend error: {exc}"

    chat["messages"].append({
        "role": "assistant",
        "content": answer
    })

    return page_html("Chat", chat_id)


@app.post("/upload", response_class=HTMLResponse)
async def upload_pdf(
    chat_id: str = Form(...),
    file: UploadFile = File(...)
):

    chat_id, _ = get_chat(chat_id)

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        return page_html(
            "Upload",
            chat_id,
            error="Only PDF files are allowed."
        )

    try:
        response = requests.post(
            f"{API_URL}/upload",
            files={
                "file": (
                    file.filename,
                    await file.read(),
                    "application/pdf"
                )
            },
            timeout=120
        )

        response.raise_for_status()

        data = response.json()

        active_pdf["name"] = data["filename"]
        active_pdf["path"] = data["pdf_path"]

        return page_html(
            "Upload",
            chat_id,
            result=f"PDF uploaded successfully: {data['filename']}"
        )

    except requests.RequestException as exc:
        return page_html(
            "Upload",
            chat_id,
            error=f"Upload failed: {exc}"
        )


@app.post("/summarize", response_class=HTMLResponse)
def summarize_pdf(
    chat_id: str = Form(...),
    pdf_path: str = Form(...)
):

    chat_id, _ = get_chat(chat_id)

    try:
        response = requests.post(
            f"{API_URL}/summarize",
            json={"pdf_path": pdf_path},
            timeout=300
        )

        response.raise_for_status()

        return page_html(
            "Summarize",
            chat_id,
            result=response.json().get(
                "summary",
                "No summary received."
            )
        )

    except requests.RequestException as exc:
        return page_html(
            "Summarize",
            chat_id,
            error=f"Summary failed: {exc}"
        )


@app.post("/compare", response_class=HTMLResponse)
def compare_pdfs(
    chat_id: str = Form(...),
    pdf_path_1: str = Form(...),
    pdf_path_2: str = Form(...)
):

    chat_id, _ = get_chat(chat_id)

    try:
        response = requests.post(
            f"{API_URL}/compare",
            json={
                "pdf_path_1": pdf_path_1,
                "pdf_path_2": pdf_path_2
            },
            timeout=300
        )

        response.raise_for_status()

        return page_html(
            "Compare",
            chat_id,
            result=response.json().get(
                "comparison",
                "No comparison received."
            )
        )

    except requests.RequestException as exc:
        return page_html(
            "Compare",
            chat_id,
            error=f"Comparison failed: {exc}"
        )
