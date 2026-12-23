
import { useEffect, useMemo, useRef, useState } from "react";
import "./App.css";

const API = "http://127.0.0.1:8000";
const PROFILE_NAME = "Akshata Kamble";

function App() {
  const [documents, setDocuments] = useState([]);
  const [activeDoc, setActiveDoc] = useState(null);
  const [search, setSearch] = useState("");
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [history, setHistory] = useState([]);
  const [activePage, setActivePage] = useState("Home");
  const [loading, setLoading] = useState(false);
  const [notice, setNotice] = useState("");
  const [error, setError] = useState("");
  const [profileOpen, setProfileOpen] = useState(false);
  const [accountModal, setAccountModal] = useState("");
  const [loggedIn, setLoggedIn] = useState(
    localStorage.getItem("documind_logged_in") === "true"
  );
  const [theme, setTheme] = useState("light");
  const [compareDoc, setCompareDoc] = useState("");
  const [result, setResult] = useState("");
  const [resultTitle, setResultTitle] = useState("");
  const [feedback, setFeedback] = useState("");
  const [chatCount, setChatCount] = useState(
    Number(localStorage.getItem("documind_chat_count") || 0)
  );

  const fileInput = useRef(null);
  const chatEnd = useRef(null);

  const filteredDocuments = useMemo(
    () =>
      documents.filter((doc) =>
        doc.filename.toLowerCase().includes(search.toLowerCase())
      ),
    [documents, search]
  );

  // Load documents and saved history
  useEffect(() => {
    loadDocuments();

    try {
      const savedHistory = JSON.parse(
        localStorage.getItem("documind_history") || "[]"
      );
      setHistory(savedHistory);
    } catch {
      setHistory([]);
    }
  }, []);

  useEffect(() => {
    chatEnd.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  // Suggested questions based on selected PDF
  const suggestedQuestions = useMemo(() => {
    const filename = activeDoc?.filename?.toLowerCase() || "";

    if (filename === "bankingpolicy.pdf") {
      return [
        "What is the minimum opening balance for a savings account?",
        "What is the daily ATM withdrawal limit?",
        "Which page mentions the savings account opening balance?",
      ];
    }

    if (filename === "companyleavepolicy.pdf") {
      return [
        "How many annual leave days are available?",
        "What does the policy say about sick leave?",
        "How many days per week does the company work?",
      ];
    }

    return [
      "Give me a summary of this document.",
      "What are the important points in this document?",
      "What information is available on page 1?",
    ];
  }, [activeDoc]);

  function showNotice(message) {
    setNotice(message);
    setTimeout(() => setNotice(""), 3000);
  }

  // Get documents from FastAPI
  async function loadDocuments() {
    try {
      const response = await fetch(`${API}/documents`);

      if (!response.ok) {
        throw new Error("Could not load documents.");
      }

      const data = await response.json();
      const docs = data.documents || [];

      setDocuments(docs);

      setActiveDoc((current) => {
        if (current) {
          return (
            docs.find((doc) => doc.filename === current.filename) ||
            docs[0] ||
            null
          );
        }

        return docs[0] || null;
      });
    } catch {
      setError("Backend connection failed. Please start FastAPI.");
    }
  }

  // Save conversation in browser
  function saveHistory(questionText, answerText, filename) {
    const entry = {
      id: Date.now(),
      question: questionText,
      answer: answerText,
      document: filename,
      date: new Date().toLocaleString(),
    };

    setHistory((previous) => {
      const updated = [entry, ...previous];

      localStorage.setItem(
        "documind_history",
        JSON.stringify(updated)
      );

      return updated;
    });
  }

  // Upload PDF to backend
  async function handleUpload(event) {
    const file = event.target.files?.[0];
    event.target.value = "";

    if (!file) return;

    if (
      file.type !== "application/pdf" &&
      !file.name.toLowerCase().endsWith(".pdf")
    ) {
      showNotice("Please select a PDF file.");
      return;
    }

    const formData = new FormData();
    formData.append("file", file);

    setLoading(true);
    setError("");

    try {
      const response = await fetch(`${API}/upload`, {
        method: "POST",
        body: formData,
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Upload failed.");
      }

      await loadDocuments();
      setActivePage("Home");
      setMessages([]);
      showNotice("PDF uploaded successfully!");
    } catch (err) {
      showNotice(err.message || "PDF upload failed.");
    } finally {
      setLoading(false);
    }
  }

  // Ask question using FastAPI /ask endpoint
  async function sendMessage(text = question) {
    const cleanText = text.trim();

    if (!cleanText) {
      showNotice("Please enter your question.");
      return;
    }

    if (!activeDoc) {
      showNotice("Please upload or select a PDF first.");
      return;
    }

    setMessages((previous) => [
      ...previous,
      { role: "user", text: cleanText },
    ]);

    setQuestion("");
    setLoading(true);
    setError("");

    try {
      const response = await fetch(`${API}/ask`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          question: cleanText,
          pdf_path: activeDoc.pdf_path,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Could not get an answer.");
      }

      const answerText =
        data.answer || "No answer was returned by the AI.";

      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          text: answerText,
        },
      ]);

      saveHistory(cleanText, answerText, activeDoc.filename);

      setChatCount((previous) => {
        const updated = previous + 1;

        localStorage.setItem(
          "documind_chat_count",
          String(updated)
        );

        return updated;
      });
    } catch (err) {
      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          text: `Error: ${err.message}. Please check that the backend is running.`,
        },
      ]);
    } finally {
      setLoading(false);
    }
  }

  // Summarize selected PDF
  async function summarizeDocument() {
    if (!activeDoc) {
      showNotice("Please select a PDF first.");
      return;
    }

    setLoading(true);
    setResult("");
    setResultTitle("Document Summary");

    try {
      const response = await fetch(`${API}/summarize`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          pdf_path: activeDoc.pdf_path,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Summary failed.");
      }

      setResult(data.summary);
      setActivePage("Results");
      showNotice("Summary generated successfully.");
    } catch (err) {
      showNotice(err.message);
    } finally {
      setLoading(false);
    }
  }

  // Compare two PDFs
  async function compareDocuments() {
    if (!activeDoc || !compareDoc) {
      showNotice("Please select two documents.");
      return;
    }

    if (activeDoc.filename === compareDoc) {
      showNotice("Please choose two different PDFs.");
      return;
    }

    setLoading(true);
    setResult("");
    setResultTitle("Document Comparison");

    try {
      const response = await fetch(`${API}/compare`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          pdf_path_1: activeDoc.pdf_path,
          pdf_path_2: `uploaded_pdfs/${compareDoc}`,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Comparison failed.");
      }

      setResult(data.comparison);
      setActivePage("Results");
      showNotice("Comparison completed.");
    } catch (err) {
      showNotice(err.message);
    } finally {
      setLoading(false);
    }
  }

  // Download selected PDF
  function downloadDocument() {
    if (!activeDoc) {
      showNotice("Please select a document.");
      return;
    }

    const link = document.createElement("a");

    link.href = `${API}/files/${encodeURIComponent(
      activeDoc.filename
    )}`;

    link.download = activeDoc.filename;

    document.body.appendChild(link);
    link.click();
    link.remove();
  }

  // Copy PDF link
  async function shareDocument() {
    if (!activeDoc) return;

    const url = `${API}/files/${encodeURIComponent(
      activeDoc.filename
    )}`;

    try {
      await navigator.clipboard.writeText(url);
      showNotice("PDF link copied.");
    } catch {
      showNotice("Could not copy the PDF link.");
    }
  }

  // Open saved conversation
  function openHistory(item) {
    setActivePage("Home");

    setMessages([
      { role: "user", text: item.question },
      { role: "assistant", text: item.answer },
    ]);

    const matchingDoc = documents.find(
      (doc) => doc.filename === item.document
    );

    if (matchingDoc) {
      setActiveDoc(matchingDoc);
    }
  }

  // Clear chat history
  function clearHistory() {
    if (!window.confirm("Clear all chat history?")) return;

    setHistory([]);
    localStorage.removeItem("documind_history");

    showNotice("Chat history cleared.");
  }

  // Demo login
  function login() {
    localStorage.setItem("documind_logged_in", "true");
    setLoggedIn(true);
    setAccountModal("");

    showNotice("Welcome to DocuMind AI!");
  }

  function logout() {
    localStorage.removeItem("documind_logged_in");
    setLoggedIn(false);
    setProfileOpen(false);
    setAccountModal("");

    showNotice("You have logged out of this demo workspace.");
  }

  function selectPage(page) {
    setActivePage(page);
    setProfileOpen(false);
  }

  return (
    <div
      className={`app-shell ${
        theme === "dark" ? "dark-theme" : ""
      }`}
    >
      {/* SIDEBAR */}
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-logo">🤖</div>

          <div className="brand-text">
            <strong>AI Document</strong>
            <strong>Assistant</strong>
          </div>
        </div>

        <nav className="navigation">
          {[
            ["⌂", "Home"],
            ["▤", "My Documents"],
            ["▢", "Chat History"],
            ["▥", "Analytics"],
            ["⚙", "Settings"],
          ].map(([icon, label]) => (
            <button
              key={label}
              className={`nav-item ${
                activePage === label ? "selected" : ""
              }`}
              onClick={() => selectPage(label)}
            >
              <span>{icon}</span>
              {label}
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="powered-box">
            <span>Powered by</span>
            <strong>Generative AI ✨</strong>
          </div>

          <div className="profile-area">
            <button
              className="profile"
              onClick={() => setProfileOpen(!profileOpen)}
            >
              <div className="profile-avatar">A</div>

              <div className="profile-details">
                <strong>{PROFILE_NAME}</strong>
                <small>Personal Workspace</small>
              </div>

              <span>⌄</span>
            </button>

            {profileOpen && (
              <div className="profile-menu">
                <button
                  onClick={() => setAccountModal("profile")}
                >
                  👤 My Profile
                </button>

                <button
                  onClick={() => selectPage("Settings")}
                >
                  ⚙ Account Settings
                </button>

                {loggedIn ? (
                  <button onClick={logout}>↪ Logout</button>
                ) : (
                  <button
                    onClick={() => setAccountModal("login")}
                  >
                    ↪ Login
                  </button>
                )}
              </div>
            )}
          </div>
        </div>
      </aside>

      {/* MAIN AREA */}
      <main className="main-area">
        <header className="top-header">
          <div className="search-box">
            <span>⌕</span>

            <input
              placeholder="Search your documents..."
              value={search}
              onChange={(event) => {
                setSearch(event.target.value);
                setActivePage("My Documents");
              }}
            />
          </div>

          <div className="header-actions">
            <button
              className="theme-button"
              title="Change theme"
              onClick={() =>
                setTheme((previous) =>
                  previous === "light" ? "dark" : "light"
                )
              }
            >
              {theme === "light" ? "☾" : "☀"}
            </button>

            <label className="upload-button">
              ⇧ Upload Document

              <input
                ref={fileInput}
                type="file"
                accept=".pdf,application/pdf"
                hidden
                onChange={handleUpload}
              />
            </label>
          </div>
        </header>

        {notice && <div className="toast">{notice}</div>}
        {error && <div className="error-banner">{error}</div>}

        {/* HOME PAGE */}
        {activePage === "Home" && (
          <>
            <section className="hero-banner">
              <div className="hero-content">
                <h1>
                  Your Smart <span>Document Assistant</span>
                </h1>

                <p>
                  Upload, Ask, and Get Instant Answers from Your Documents
                </p>
              </div>

              <div className="hero-robot">🤖</div>
            </section>

            <section className="dashboard-grid">
              {/* DOCUMENT LIST */}
              <div className="documents-panel">
                <div className="panel-heading">
                  <h3>📁 Your Documents</h3>

                  <button
                    className="add-button"
                    onClick={() => fileInput.current?.click()}
                  >
                    +
                  </button>
                </div>

                <div className="document-list">
                  {filteredDocuments.map((doc) => (
                    <button
                      key={doc.filename}
                      className={`document-item ${
                        activeDoc?.filename === doc.filename
                          ? "active-doc"
                          : ""
                      }`}
                      onClick={() => {
                        setActiveDoc(doc);
                        setMessages([]);
                        setFeedback("");
                      }}
                    >
                      <span className="pdf-icon">PDF</span>

                      <span className="document-details">
                        <strong>{doc.filename}</strong>

                        <small>
                          {(doc.size / (1024 * 1024)).toFixed(2)} MB
                        </small>
                      </span>
                    </button>
                  ))}

                  {filteredDocuments.length === 0 && (
                    <p className="empty-state">
                      No documents found. Upload a PDF to begin.
                    </p>
                  )}
                </div>
              </div>

              {/* CHAT PANEL */}
              <div className="chat-panel">
                <div className="chat-header">
                  <div>
                    <h3>AI Document Chat</h3>

                    <small>
                      {activeDoc?.filename ||
                        "Select a PDF to start"}
                    </small>
                  </div>

                  <span className="online-indicator">
                    ● AI Ready
                  </span>
                </div>

                <div className="chat-messages">
                  {messages.length === 0 && (
                    <div className="chat-welcome">
                      <div className="welcome-icon">🤖</div>

                      <h3>Hello! How can I help?</h3>

                      <p>
                        Select a PDF and ask questions about its contents.
                      </p>
                    </div>
                  )}

                  {messages.map((message, index) => (
                    <div
                      key={index}
                      className={`chat-message ${message.role}`}
                    >
                      {message.role === "assistant" && (
                        <div className="ai-avatar">🤖</div>
                      )}

                      <div className="message-content">
                        <div
                          className={
                            message.role === "user"
                              ? "user-bubble"
                              : "answer-card"
                          }
                        >
                          {message.role === "assistant" && (
                            <div className="answer-title">
                              ✨ AI Response
                            </div>
                          )}

                          <p>{message.text}</p>
                        </div>
                      </div>
                    </div>
                  ))}

                  {loading && (
                    <div className="loading-message">
                      <span className="spinner"></span>
                      AI is processing your request...
                    </div>
                  )}

                  <div ref={chatEnd} />
                </div>

                {/* FEEDBACK */}
                <div className="feedback-actions">
                  <button
                    className={
                      feedback === "Helpful"
                        ? "feedback-active"
                        : ""
                    }
                    onClick={() => {
                      setFeedback("Helpful");
                      showNotice("Thank you for your feedback.");
                    }}
                  >
                    Helpful 👍
                  </button>

                  <button
                    className={
                      feedback === "Not Helpful"
                        ? "feedback-active"
                        : ""
                    }
                    onClick={() => {
                      setFeedback("Not Helpful");
                      showNotice("Thank you for your feedback.");
                    }}
                  >
                    Not Helpful 👎
                  </button>
                </div>

                {/* PDF BASED SUGGESTED QUESTIONS */}
                <div className="suggestions">
                  <h4>✨ Suggested Questions</h4>

                  <div className="suggestion-list">
                    {suggestedQuestions.map((item) => (
                      <button
                        key={item}
                        disabled={!activeDoc || loading}
                        onClick={() => sendMessage(item)}
                      >
                        {item}
                      </button>
                    ))}
                  </div>
                </div>

                {/* ASK YOUR OWN QUESTION */}
                <form
                  className="chat-input"
                  onSubmit={(event) => {
                    event.preventDefault();
                    sendMessage();
                  }}
                >
                  <input
                    value={question}
                    onChange={(event) =>
                      setQuestion(event.target.value)
                    }
                    placeholder="Ask anything about your document..."
                    disabled={!activeDoc || loading}
                  />

                  <button
                    type="submit"
                    disabled={
                      !activeDoc || loading || !question.trim()
                    }
                  >
                    ➤
                  </button>
                </form>
              </div>

              {/* RIGHT PANEL */}
              <div className="right-panel">
                <div className="pdf-preview-card">
                  <div className="pdf-heading">
                    <span className="pdf-icon">PDF</span>

                    <strong>
                      {activeDoc?.filename ||
                        "No document selected"}
                    </strong>
                  </div>

                  {activeDoc ? (
                    <iframe
                      title="PDF Preview"
                      className="pdf-frame"
                      src={`${API}${activeDoc.preview_url}#toolbar=1`}
                    />
                  ) : (
                    <div className="no-preview">
                      <span>📄</span>
                      <p>Upload a PDF to preview it here.</p>
                    </div>
                  )}
                </div>

                <div className="document-info-card">
                  <h3>🔵 Document Info</h3>

                  <div>
                    <span>Type</span>
                    <strong>PDF</strong>
                  </div>

                  <div>
                    <span>Size</span>

                    <strong>
                      {activeDoc
                        ? `${(
                            activeDoc.size /
                            (1024 * 1024)
                          ).toFixed(2)} MB`
                        : "—"}
                    </strong>
                  </div>

                  <div>
                    <span>Status</span>
                    <strong>
                      {activeDoc ? "Available" : "—"}
                    </strong>
                  </div>
                </div>

                {/* QUICK ACTIONS */}
                <div className="quick-actions-card">
                  <h3>⚡ Quick Actions</h3>

                  <div className="quick-buttons">
                    <button
                      onClick={summarizeDocument}
                      disabled={!activeDoc || loading}
                    >
                      ✨ Summarize
                    </button>

                    <button
                      onClick={downloadDocument}
                      disabled={!activeDoc}
                    >
                      ⇩ Download
                    </button>

                    <button
                      onClick={shareDocument}
                      disabled={!activeDoc}
                    >
                      ♧ Share
                    </button>
                  </div>
                </div>

                {/* COMPARE DOCUMENTS */}
                <div className="quick-actions-card">
                  <h3>📑 Compare Documents</h3>

                  <select
                    value={compareDoc}
                    onChange={(event) =>
                      setCompareDoc(event.target.value)
                    }
                  >
                    <option value="">Select another PDF</option>

                    {documents
                      .filter(
                        (doc) =>
                          doc.filename !== activeDoc?.filename
                      )
                      .map((doc) => (
                        <option
                          key={doc.filename}
                          value={doc.filename}
                        >
                          {doc.filename}
                        </option>
                      ))}
                  </select>

                  <button
                    className="primary-action"
                    onClick={compareDocuments}
                    disabled={
                      !activeDoc || !compareDoc || loading
                    }
                  >
                    Compare PDFs
                  </button>
                </div>
              </div>
            </section>
          </>
        )}

        {/* MY DOCUMENTS */}
        {activePage === "My Documents" && (
          <section className="content-page">
            <div className="page-heading">
              <div>
                <h1>My Documents</h1>
                <p>
                  Manage and preview your uploaded PDF documents.
                </p>
              </div>

              <button
                className="primary-action"
                onClick={() => fileInput.current?.click()}
              >
                + Upload PDF
              </button>
            </div>

            <div className="document-table">
              <div className="table-header">
                <span>Document Name</span>
                <span>File Size</span>
                <span>Type</span>
                <span>Action</span>
              </div>

              {filteredDocuments.map((doc) => (
                <div className="table-row" key={doc.filename}>
                  <span>📄 {doc.filename}</span>

                  <span>
                    {(doc.size / (1024 * 1024)).toFixed(2)} MB
                  </span>

                  <span>PDF</span>

                  <span>
                    <button
                      onClick={() => {
                        setActiveDoc(doc);
                        setActivePage("Home");
                        setMessages([]);
                      }}
                    >
                      Open
                    </button>
                  </span>
                </div>
              ))}

              {filteredDocuments.length === 0 && (
                <p className="empty-state">
                  No documents available.
                </p>
              )}
            </div>
          </section>
        )}

        {/* CHAT HISTORY */}
        {activePage === "Chat History" && (
          <section className="content-page">
            <div className="page-heading">
              <div>
                <h1>Chat History</h1>
                <p>
                  Review your previous document conversations.
                </p>
              </div>

              <button
                className="danger-action"
                onClick={clearHistory}
              >
                Clear History
              </button>
            </div>

            {history.length === 0 ? (
              <div className="empty-card">
                <span>💬</span>
                <h3>No chat history yet</h3>
                <p>
                  Your questions and AI answers will appear here.
                </p>
              </div>
            ) : (
              <div className="history-list">
                {history.map((item) => (
                  <button
                    className="history-item"
                    key={item.id}
                    onClick={() => openHistory(item)}
                  >
                    <strong>{item.question}</strong>
                    <p>{item.answer}</p>

                    <small>
                      📄 {item.document} · {item.date}
                    </small>
                  </button>
                ))}
              </div>
            )}
          </section>
        )}

        {/* ANALYTICS */}
        {activePage === "Analytics" && (
          <section className="content-page">
            <div className="page-heading">
              <div>
                <h1>Analytics</h1>
                <p>
                  Overview of your DocuMind AI workspace.
                </p>
              </div>
            </div>

            <div className="analytics-grid">
              <div className="stat-card">
                <span>📁</span>
                <small>Total Documents</small>
                <strong>{documents.length}</strong>
              </div>

              <div className="stat-card">
                <span>💬</span>
                <small>Questions Asked</small>
                <strong>{chatCount}</strong>
              </div>

              <div className="stat-card">
                <span>🕘</span>
                <small>Saved Conversations</small>
                <strong>{history.length}</strong>
              </div>
            </div>

            <div className="analytics-details">
              <h3>Recent Documents</h3>

              {documents.slice(0, 5).map((doc) => (
                <p key={doc.filename}>
                  📄 {doc.filename}
                </p>
              ))}

              {documents.length === 0 && (
                <p>No documents uploaded yet.</p>
              )}
            </div>
          </section>
        )}

        {/* SETTINGS */}
        {activePage === "Settings" && (
          <section className="content-page">
            <div className="page-heading">
              <div>
                <h1>Settings</h1>
                <p>Manage your workspace preferences.</p>
              </div>
            </div>

            <div className="settings-card">
              <h3>👤 Profile Information</h3>

              <div className="profile-large">
                <div className="profile-avatar large">A</div>

                <div>
                  <strong>{PROFILE_NAME}</strong>
                  <p>Personal Workspace</p>
                </div>
              </div>

              <div className="settings-row">
                <span>Account status</span>

                <strong>
                  {loggedIn ? "Demo logged in" : "Guest mode"}
                </strong>
              </div>

              <div className="settings-row">
                <span>Application</span>
                <strong>DocuMind AI</strong>
              </div>

              <div className="settings-row">
                <span>AI Model</span>
                <strong>Ollama · Llama 3.2</strong>
              </div>

              <button
                className="primary-action"
                onClick={() => setAccountModal("profile")}
              >
                View Profile
              </button>
            </div>

            <div className="settings-card">
              <h3>🎨 Appearance</h3>
              <p>Choose how DocuMind AI looks.</p>

              <button
                className="primary-action"
                onClick={() =>
                  setTheme((previous) =>
                    previous === "light" ? "dark" : "light"
                  )
                }
              >
                Switch to {theme === "light" ? "Dark" : "Light"} Theme
              </button>
            </div>

            <div className="settings-card">
              <h3>🔐 Account</h3>

              {loggedIn ? (
                <button
                  className="danger-action"
                  onClick={logout}
                >
                  Logout
                </button>
              ) : (
                <button
                  className="primary-action"
                  onClick={() => setAccountModal("login")}
                >
                  Login
                </button>
              )}
            </div>
          </section>
        )}

        {/* SUMMARY AND COMPARISON RESULTS */}
        {activePage === "Results" && (
          <section className="content-page">
            <div className="page-heading">
              <div>
                <h1>{resultTitle}</h1>
                <p>
                  Generated using your selected PDF documents.
                </p>
              </div>

              <button
                className="primary-action"
                onClick={() => setActivePage("Home")}
              >
                Back to Dashboard
              </button>
            </div>

            <div className="result-card">
              {loading ? "Processing..." : result}
            </div>
          </section>
        )}
      </main>

      {/* ACCOUNT MODAL */}
      {accountModal && (
        <div
          className="modal-overlay"
          onClick={() => setAccountModal("")}
        >
          <div
            className="account-modal"
            onClick={(event) => event.stopPropagation()}
          >
            <button
              className="modal-close"
              onClick={() => setAccountModal("")}
            >
              ×
            </button>

            {accountModal === "profile" ? (
              <>
                <div className="profile-avatar large">A</div>

                <h2>{PROFILE_NAME}</h2>
                <p>Personal Workspace</p>
                <p>DocuMind AI User Profile</p>

                <button
                  className="primary-action"
                  onClick={() => setAccountModal("")}
                >
                  Close
                </button>
              </>
            ) : (
              <>
                <div className="welcome-icon">🤖</div>

                <h2>Welcome to DocuMind AI</h2>
                <p>Continue to your personal workspace.</p>

                <button
                  className="primary-action"
                  onClick={login}
                >
                  Login to Demo Workspace
                </button>

                <small>
                  Demo login only. Secure account authentication
                  is not connected yet.
                </small>
              </>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
