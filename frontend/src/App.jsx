
import { useState } from "react";
import GoogleSignInButton from "./GoogleSignInButton";
import CareerAnalysis from "./CareerAnalysis";
import HistoryPage from "./HistoryPage";
import SettingsPage from "./SettingsPage";
import "./App.css";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";
const MAX_RESUME_SIZE = 10 * 1024 * 1024;

const navigation = [
  {
    section: "WORKSPACE",
    items: [
      { icon: "01", label: "Dashboard" },
      { icon: "AI", label: "AI Career Assistant" },
      { icon: "CV", label: "Resume Analyzer" },
      { icon: "JB", label: "Job Analysis" },
      { icon: "SG", label: "Skill Gap Analysis" },
    ],
  },
  {
    section: "PERSONAL",
    items: [
      { icon: "H", label: "History" },
      { icon: "S", label: "Settings" },
    ],
  },
];

const tools = [
  {
    icon: "CV",
    label: "GET STARTED",
    title: "Resume Analyzer",
    description:
      "Upload your resume and explore your experience, skills, and career strengths.",
    action: "Upload your resume",
    page: "Resume Analyzer",
  },
  {
    icon: "AI",
    label: "AI ASSISTANT",
    title: "Career Assistant",
    description:
      "Ask career questions, explore learning paths, and get guidance for your goals.",
    action: "Start a conversation",
    page: "AI Career Assistant",
  },
  {
    icon: "JB",
    label: "CAREER DISCOVERY",
    title: "Job Analysis",
    description:
      "Understand job descriptions, required technologies, and important qualifications.",
    action: "Analyze a job",
    page: "Job Analysis",
  },
  {
    icon: "SG",
    label: "GROWTH PLANNER",
    title: "Skill Gap Analysis",
    description:
      "Compare your current skills with job requirements and identify learning areas.",
    action: "Explore skill gaps",
    page: "Skill Gap Analysis",
  },
];

async function readApiResponse(response) {
  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(
      data.detail || data.message || `Request failed (${response.status}).`
    );
  }

  return data;
}

function AuthScreen({ onAuthenticated }) {
  const [mode, setMode] = useState("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [googleLoading, setGoogleLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const handleGoogleCredential = async (credential) => {
    setError("");
    setSuccess("");
    setGoogleLoading(true);

    try {
      const googleResponse = await fetch(`${API_BASE_URL}/auth/google`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ credential }),
      });

      const googleData = await readApiResponse(googleResponse);
      const token = googleData.access_token;

      if (!token) {
        throw new Error("The server did not return an access token.");
      }

      const profileResponse = await fetch(`${API_BASE_URL}/auth/me`, {
        headers: { Authorization: `Bearer ${token}` },
      });

      const profileData = await readApiResponse(profileResponse);
      onAuthenticated(token, profileData.user);
    } catch (err) {
      setError(err.message || "Unable to sign in with Google.");
    } finally {
      setGoogleLoading(false);
    }
  };

  const handleSubmit = async (event) => {
    event.preventDefault();

    setError("");
    setSuccess("");

    const normalizedEmail = email.trim().toLowerCase();

    if (!normalizedEmail || !password) {
      setError("Please enter your email and password.");
      return;
    }

    if (mode === "register" && password.length < 8) {
      setError("Your password must contain at least 8 characters.");
      return;
    }

    setLoading(true);

    try {
      if (mode === "register") {
        const response = await fetch(`${API_BASE_URL}/auth/register`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            email: normalizedEmail,
            password,
          }),
        });

        await readApiResponse(response);

        setMode("login");
        setPassword("");
        setSuccess("Account created successfully. Please log in.");
        return;
      }

      const loginResponse = await fetch(`${API_BASE_URL}/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          email: normalizedEmail,
          password,
        }),
      });

      const loginData = await readApiResponse(loginResponse);
      const token = loginData.access_token;

      if (!token) {
        throw new Error("The server did not return an access token.");
      }

      const profileResponse = await fetch(`${API_BASE_URL}/auth/me`, {
        headers: { Authorization: `Bearer ${token}` },
      });

      const profileData = await readApiResponse(profileResponse);
      onAuthenticated(token, profileData.user);
    } catch (err) {
      setError(
        err.message ||
          "Unable to connect to the backend. Check whether the server is running."
      );
    } finally {
      setLoading(false);
    }
  };

  const changeMode = (nextMode) => {
    setMode(nextMode);
    setError("");
    setSuccess("");
    setPassword("");
  };

  return (
    <div className="app-container auth-screen">
      <div className="ambient ambient-one" />
      <div className="ambient ambient-two" />
      <div className="ambient ambient-three" />

      <div className="auth-card">
        <div className="auth-brand">
          <div className="brand-mark">C</div>
          <div>
            <div className="logo">
              Career<span>IQ</span>
            </div>
            <div className="logo-subtitle">INTELLIGENCE PLATFORM</div>
          </div>
        </div>

        <div className="auth-heading">
          <div className="eyebrow">YOUR CAREER. YOUR FUTURE.</div>
          <h1>
            {mode === "login" ? (
              <>
                Welcome <span>back.</span>
              </>
            ) : (
              <>
                Start your <span>journey.</span>
              </>
            )}
          </h1>
          <p>
            {mode === "login"
              ? "Sign in to continue to your career workspace."
              : "Create your account and explore your career possibilities."}
          </p>
        </div>

        <form className="auth-form" onSubmit={handleSubmit}>
          <label htmlFor="auth-email">Email address</label>
          <input
            id="auth-email"
            type="email"
            autoComplete="email"
            placeholder="you@example.com"
            value={email}
            onChange={(event) => setEmail(event.target.value)}
            required
          />

          <label htmlFor="auth-password">Password</label>
          <input
            id="auth-password"
            type="password"
            autoComplete={
              mode === "login" ? "current-password" : "new-password"
            }
            placeholder="Enter your password"
            value={password}
            onChange={(event) => setPassword(event.target.value)}
            minLength={mode === "register" ? 8 : undefined}
            maxLength={128}
            required
          />

          {error && (
            <div className="auth-message auth-error" role="alert">
              {error}
            </div>
          )}

          {success && (
            <div className="auth-message auth-success" role="status">
              {success}
            </div>
          )}

          <button
            className="auth-submit"
            type="submit"
            disabled={loading || googleLoading}
          >
            {loading
              ? "Please wait..."
              : mode === "login"
                ? "Sign in"
                : "Create account"}
            {!loading && <span>→</span>}
          </button>
        </form>

        <div className="auth-divider">
          <span>OR</span>
        </div>

        <GoogleSignInButton
          onCredential={handleGoogleCredential}
          disabled={loading || googleLoading}
        />

        {googleLoading && (
          <div className="auth-message" role="status">
            Signing in with Google...
          </div>
        )}

        <div className="auth-switch">
          {mode === "login" ? (
            <>
              Don't have an account?{" "}
              <button type="button" onClick={() => changeMode("register")}>
                Create account
              </button>
            </>
          ) : (
            <>
              Already have an account?{" "}
              <button type="button" onClick={() => changeMode("login")}>
                Sign in
              </button>
            </>
          )}
        </div>

        <p className="auth-footer">
          CareerIQ · AI Career Intelligence Agent
        </p>
      </div>
    </div>
  );
}

function AssistantChat({
  question,
  setQuestion,
  messages,
  loading,
  error,
  onSubmit,
  onSuggestion,
  showSuggestions = false,
}) {
  return (
    <section className="assistant-card">
      <div className="assistant-decoration" />

      <div className="assistant-header">
        <div className="assistant-title">
          <div className="assistant-avatar">
            <span>AI</span>
          </div>
          <div>
            <h3>CareerIQ Assistant</h3>
            <p>Your AI career companion</p>
          </div>
        </div>

        <span className="online-indicator">
          <span className="pulse-dot" />
          ONLINE
        </span>
      </div>

      <div className="assistant-message">
        <div className="assistant-message-icon">AI</div>
        <p>
          Hello! What would you like to achieve in your career today?
        </p>
      </div>

      {messages.length > 0 && (
        <div
          className="chat-history"
          aria-live="polite"
          style={{
            display: "flex",
            flexDirection: "column",
            gap: "12px",
            margin: "18px 0",
          }}
        >
          {messages.map((message, index) => (
            <div
              key={`${index}-${message.role}`}
              className="assistant-message"
              style={{
                marginLeft: message.role === "user" ? "auto" : "0",
                maxWidth: "90%",
                background:
                  message.role === "user"
                    ? "rgba(100, 116, 255, 0.14)"
                    : undefined,
                border:
                  message.role === "user"
                    ? "1px solid rgba(100, 116, 255, 0.25)"
                    : undefined,
              }}
            >
              <div className="assistant-message-icon">
                {message.role === "user" ? "YOU" : "AI"}
              </div>
              <p style={{ whiteSpace: "pre-wrap" }}>{message.content}</p>
            </div>
          ))}
        </div>
      )}

      {loading && (
        <div className="assistant-message" role="status">
          <div className="assistant-message-icon">AI</div>
          <p>Thinking... Please wait for the response.</p>
        </div>
      )}

      {error && (
        <div className="auth-message auth-error" role="alert">
          {error}
        </div>
      )}

      {showSuggestions && (
        <div className="suggestion-list">
          <button
            type="button"
            onClick={() =>
              onSuggestion(
                "How should I prepare for a software developer role?"
              )
            }
          >
            How should I prepare for a software developer role?
          </button>

          <button
            type="button"
            onClick={() => onSuggestion("What skills should I learn next?")}
          >
            What skills should I learn next?
          </button>
        </div>
      )}

      <form className="assistant-form" onSubmit={onSubmit}>
        <input
          type="text"
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          placeholder="Ask anything about your career..."
          aria-label="Ask your career assistant"
          maxLength={5000}
          disabled={loading}
        />
        <button
          type="submit"
          aria-label="Send question"
          disabled={loading || !question.trim()}
        >
          {loading ? "..." : "→"}
        </button>
      </form>

      <p className="assistant-note">
        {loading
          ? "Your question is being processed by the AI assistant."
          : "Powered by your CareerIQ AI backend."}
      </p>
    </section>
  );
}

function App() {
  const [token, setToken] = useState("");
  const [user, setUser] = useState(null);
  const [activePage, setActivePage] = useState("Dashboard");
  const [resumeFile, setResumeFile] = useState("");
  const [resumeDocumentId, setResumeDocumentId] = useState("");
  const [resumePages, setResumePages] = useState(0);
  const [resumeChunks, setResumeChunks] = useState(0);
  const [resumeUploading, setResumeUploading] = useState(false);
  const [resumeAnalyzing, setResumeAnalyzing] = useState(false);
  const [resumeUploadError, setResumeUploadError] = useState("");
  const [resumeUploadMessage, setResumeUploadMessage] = useState("");
  const [resumeAnalysis, setResumeAnalysis] = useState("");
  const [question, setQuestion] = useState("");

  const [threadId, setThreadId] = useState("");
  const [messages, setMessages] = useState([]);
  const [chatLoading, setChatLoading] = useState(false);
  const [chatError, setChatError] = useState("");

  const clearResumeState = () => {
    setResumeFile("");
    setResumeDocumentId("");
    setResumePages(0);
    setResumeChunks(0);
    setResumeUploading(false);
    setResumeAnalyzing(false);
    setResumeUploadError("");
    setResumeUploadMessage("");
    setResumeAnalysis("");
  };

  const handleAuthenticated = (accessToken, authenticatedUser) => {
    setToken(accessToken);
    setUser(authenticatedUser);
    setActivePage("Dashboard");
    clearResumeState();
    setThreadId("");
    setMessages([]);
    setChatError("");
  };

  const handleLogout = () => {
    setToken("");
    setUser(null);
    setActivePage("Dashboard");
    clearResumeState();
    setQuestion("");
    setThreadId("");
    setMessages([]);
    setChatError("");
    setChatLoading(false);
  };

  const handleOpenConversation = (selectedThreadId, selectedMessages) => {
    setThreadId(selectedThreadId);
    setMessages(selectedMessages);
    setQuestion("");
    setChatError("");
    setChatLoading(false);
    setActivePage("AI Career Assistant");
  };

  const handleQuestionSubmit = async (event) => {
    event.preventDefault();

    const trimmedQuestion = question.trim();

    if (!trimmedQuestion || chatLoading) return;

    if (!token) {
      setChatError("Your session has expired. Please sign in again.");
      return;
    }

    setActivePage("AI Career Assistant");
    setChatError("");
    setChatLoading(true);

    try {
      let activeThreadId = threadId;

      if (!activeThreadId) {
        const createResponse = await fetch(`${API_BASE_URL}/conversations`, {
          method: "POST",
          headers: {
            Authorization: `Bearer ${token}`,
            "Content-Type": "application/json",
          },
        });

        const createData = await readApiResponse(createResponse);

        if (!createData.thread_id) {
          throw new Error("The server did not return a conversation ID.");
        }

        activeThreadId = createData.thread_id;
        setThreadId(activeThreadId);
      }

      const messageResponse = await fetch(
        `${API_BASE_URL}/conversations/${encodeURIComponent(
          activeThreadId
        )}/messages`,
        {
          method: "POST",
          headers: {
            Authorization: `Bearer ${token}`,
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            question: trimmedQuestion,
            ...(resumeDocumentId
              ? { document_id: resumeDocumentId }
              : {}),
          }),
        }
      );

      const messageData = await readApiResponse(messageResponse);

      if (typeof messageData.answer !== "string") {
        throw new Error("The AI service returned an unexpected response.");
      }

      setMessages((previousMessages) => [
        ...previousMessages,
        { role: "user", content: trimmedQuestion },
        { role: "assistant", content: messageData.answer },
      ]);

      setQuestion("");
    } catch (err) {
      setChatError(
        err.message ||
          "Unable to get an AI response. Please check the backend and try again."
      );
    } finally {
      setChatLoading(false);
    }
  };

  const handleResumeUpload = async (event) => {
    const file = event.target.files?.[0];

    if (!file) return;

    const inputElement = event.target;
    const isPdf =
      file.type === "application/pdf" ||
      file.name.toLowerCase().endsWith(".pdf");

    if (!isPdf) {
      setResumeUploadError("Please select a PDF file.");
      inputElement.value = "";
      return;
    }

    if (file.size > MAX_RESUME_SIZE) {
      setResumeUploadError("The PDF must be 10 MB or smaller.");
      inputElement.value = "";
      return;
    }

    if (!token) {
      setResumeUploadError("Please sign in again before uploading a resume.");
      inputElement.value = "";
      return;
    }

    setActivePage("Resume Analyzer");
    setResumeUploading(true);
    setResumeAnalyzing(false);
    setResumeUploadError("");
    setResumeUploadMessage("Uploading and indexing your resume...");
    setResumeAnalysis("");
    setResumeDocumentId("");
    setResumePages(0);
    setResumeChunks(0);

    try {
      const indexFormData = new FormData();
      indexFormData.append("file", file);

      const indexResponse = await fetch(`${API_BASE_URL}/index-resume`, {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
        },
        body: indexFormData,
      });

      const indexData = await readApiResponse(indexResponse);

      if (!indexData.document_id) {
        throw new Error("The server did not return a resume document ID.");
      }

      setResumeFile(indexData.filename || file.name);
      setResumeDocumentId(indexData.document_id);
      setResumePages(indexData.total_pages || 0);
      setResumeChunks(indexData.chunks_indexed || 0);
      setResumeUploadMessage(
        "Resume indexed successfully. Preparing your analysis..."
      );

      setResumeAnalyzing(true);

      const analysisFormData = new FormData();
      analysisFormData.append("file", file);

      try {
        const analysisResponse = await fetch(
          `${API_BASE_URL}/analyze-resume`,
          {
            method: "POST",
            headers: {
              Authorization: `Bearer ${token}`,
            },
            body: analysisFormData,
          }
        );

        const analysisData = await readApiResponse(analysisResponse);

        if (typeof analysisData.analysis !== "string") {
          throw new Error("The analysis service returned an unexpected response.");
        }

        setResumeAnalysis(analysisData.analysis);
        setResumeUploadMessage(
          "Your resume has been indexed and analyzed successfully."
        );
      } catch (analysisError) {
        setResumeUploadError(
          `Your resume was indexed, but analysis could not be completed: ${
            analysisError.message || "Please try again."
          }`
        );
        setResumeUploadMessage(
          "Your resume is indexed and can now be used in AI Career Assistant."
        );
      } finally {
        setResumeAnalyzing(false);
      }
    } catch (err) {
      setResumeUploadError(
        err.message ||
          "Unable to upload your resume. Please check the backend and try again."
      );
      setResumeUploadMessage("");
      setResumeFile("");
      setResumeDocumentId("");
      setResumePages(0);
      setResumeChunks(0);
      setResumeAnalysis("");
    } finally {
      setResumeUploading(false);
      inputElement.value = "";
    }
  };

  if (!token || !user) {
    return <AuthScreen onAuthenticated={handleAuthenticated} />;
  }

  return (
    <div className="app-container">
      <div className="ambient ambient-one" />
      <div className="ambient ambient-two" />
      <div className="ambient ambient-three" />

      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">C</div>
          <div>
            <div className="logo">
              Career<span>IQ</span>
            </div>
            <div className="logo-subtitle">INTELLIGENCE PLATFORM</div>
          </div>
        </div>

        {navigation.map((group) => (
          <div className="nav-group" key={group.section}>
            <div className="nav-section">{group.section}</div>

            <nav className="nav-menu">
              {group.items.map((item) => (
                <button
                  key={item.label}
                  className={`nav-item ${
                    activePage === item.label ? "active" : ""
                  }`}
                  onClick={() => setActivePage(item.label)}
                >
                  <span className="nav-icon">{item.icon}</span>
                  <span>{item.label}</span>
                  {activePage === item.label && (
                    <span className="active-dot" />
                  )}
                </button>
              ))}
            </nav>
          </div>
        ))}

        <div className="sidebar-bottom">
          <div className="mini-orb">AI</div>
          <h4>Need career guidance?</h4>
          <p>Your next opportunity starts with the right direction.</p>
          <button onClick={() => setActivePage("AI Career Assistant")}>
            Talk to AI <span>→</span>
          </button>
        </div>

        <div className="sidebar-footer">
          <span className="footer-dot" />
          CareerIQ Workspace
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <div className="breadcrumb">
              Workspace <span>/</span> <strong>{activePage}</strong>
            </div>
            <div className="mobile-brand">CareerIQ</div>
          </div>

          <div className="topbar-right">
            <div className="system-status">
              <span className="pulse-dot" />
              AI services ready
            </div>

            <div className="account-label" title={user.email}>
              {user.email}
            </div>

            <div className="avatar">
              {user.email?.charAt(0).toUpperCase() || "U"}
            </div>

            <button
              className="logout-button"
              onClick={handleLogout}
              title="Sign out"
            >
              Logout
            </button>
          </div>
        </header>

        {activePage === "Dashboard" ? (
          <div className="page-content page-enter">
            <section className="hero">
              <div className="hero-content">
                <div className="hero-label">
                  <span className="hero-label-dot" />
                  YOUR CAREER. YOUR FUTURE.
                </div>

                <h1>
                  Build a career that
                  <br />
                  <span>moves you forward.</span>
                </h1>

                <p>
                  Your AI-powered career companion. Understand your strengths,
                  discover opportunities, and plan your next move.
                </p>

                <button
                  className="hero-button"
                  onClick={() => setActivePage("AI Career Assistant")}
                >
                  Explore AI Assistant <span>→</span>
                </button>
              </div>

              <div className="hero-visual" aria-hidden="true">
                <div className="orbit orbit-one" />
                <div className="orbit orbit-two" />
                <div className="orbit orbit-three" />
                <div className="hero-core">IQ</div>
                <div className="floating-chip chip-one">AI POWERED</div>
                <div className="floating-chip chip-two">CAREER GROWTH</div>
              </div>
              <div className="hero-glow" />
            </section>

            <section className="section-heading">
              <div>
                <div className="eyebrow">OVERVIEW</div>
                <h2>Your career workspace</h2>
                <p>Everything you need to take your next career step.</p>
              </div>
              <span className="section-caption">YOUR DASHBOARD</span>
            </section>

            <section className="stats-grid">
              <article className="stat-card">
                <div className="stat-top">
                  <span>Resume status</span>
                  <span className="stat-icon">CV</span>
                </div>
                <strong>
                  {resumeUploading
                    ? "Uploading"
                    : resumeDocumentId
                      ? "Indexed"
                      : "Not uploaded"}
                </strong>
                <p title={resumeFile}>
                  {resumeFile || "Upload your resume to get started"}
                </p>
                <div className="stat-line">
                  <span
                    style={{
                      width: resumeDocumentId
                        ? "100%"
                        : resumeUploading
                          ? "55%"
                          : "12%",
                    }}
                  />
                </div>
              </article>

              <article className="stat-card">
                <div className="stat-top">
                  <span>Career tools</span>
                  <span className="stat-icon">AI</span>
                </div>
                <strong>AI powered</strong>
                <p>Career insights and guidance</p>
                <div className="stat-line">
                  <span style={{ width: "78%" }} />
                </div>
              </article>

              <article className="stat-card">
                <div className="stat-top">
                  <span>Workspace</span>
                  <span className="stat-icon">IQ</span>
                </div>
                <strong>Ready to explore</strong>
                <p>Your career journey starts here</p>
                <div className="stat-line">
                  <span style={{ width: "62%" }} />
                </div>
              </article>
            </section>

            <section className="section-heading">
              <div>
                <div className="eyebrow">YOUR TOOLKIT</div>
                <h2>Explore your tools</h2>
                <p>Choose an area to work on.</p>
              </div>
            </section>

            <section className="tools-grid">
              {tools.map((tool, index) => (
                <article
                  className="tool-card"
                  key={tool.title}
                  style={{ animationDelay: `${index * 90}ms` }}
                >
                  <div className="tool-card-top">
                    <div className="tool-icon">{tool.icon}</div>
                    <span className="tool-label">{tool.label}</span>
                    <span className="card-arrow">↗</span>
                  </div>

                  <h3>{tool.title}</h3>
                  <p>{tool.description}</p>

                  {tool.page === "Resume Analyzer" ? (
                    <label className="tool-action upload-action">
                      {tool.action} <span>↑</span>
                      <input
                        type="file"
                        accept=".pdf,application/pdf"
                        onChange={handleResumeUpload}
                        hidden
                        disabled={resumeUploading || resumeAnalyzing}
                      />
                    </label>
                  ) : (
                    <button
                      className="tool-action"
                      onClick={() => setActivePage(tool.page)}
                    >
                      {tool.action} <span>→</span>
                    </button>
                  )}
                </article>
              ))}
            </section>

            <section className="section-heading">
              <div>
                <div className="eyebrow">AI WORKSPACE</div>
                <h2>Ask your career assistant</h2>
                <p>Start with a question. Build with clarity.</p>
              </div>
            </section>

            <AssistantChat
              question={question}
              setQuestion={setQuestion}
              messages={messages}
              loading={chatLoading}
              error={chatError}
              onSubmit={handleQuestionSubmit}
              onSuggestion={(suggestion) => setQuestion(suggestion)}
              showSuggestions
            />

            <section className="section-heading">
              <div>
                <div className="eyebrow">YOUR ROADMAP</div>
                <h2>Your next steps</h2>
                <p>A clearer path starts here.</p>
              </div>
            </section>

            <section className="steps-list">
              {[
                {
                  number: "01",
                  title: "Upload your resume",
                  description: "Give your AI assistant career context.",
                },
                {
                  number: "02",
                  title: "Explore job opportunities",
                  description: "Understand what employers need.",
                },
                {
                  number: "03",
                  title: "Plan your growth",
                  description: "Turn skill gaps into learning goals.",
                },
              ].map((step) => (
                <article className="step-card" key={step.number}>
                  <span className="step-number">{step.number}</span>
                  <h4>{step.title}</h4>
                  <p>{step.description}</p>
                </article>
              ))}
            </section>

            <footer className="footer">
              CareerIQ <span>·</span> AI Career Intelligence Agent
              <p>Built to help you move forward.</p>
            </footer>
          </div>
        ) : (
          <section className="page-placeholder page-enter">
            <div className="placeholder-orb">IQ</div>
            <div className="eyebrow">CAREERIQ WORKSPACE</div>
            <h1>{activePage}</h1>

            {activePage === "History" && (
              <HistoryPage
                token={token}
                API_BASE_URL={API_BASE_URL}
                onOpenConversation={handleOpenConversation}
              />
            )}

            {activePage === "Settings" && (
              <SettingsPage
                user={user}
                onLogout={handleLogout}
              />
            )}

            {activePage === "AI Career Assistant" && (
              <>
                <p>
                  Ask questions about career paths, software development,
                  technical skills, interviews, and professional growth.
                  {resumeDocumentId
                    ? " Your indexed resume is available as context for resume-related questions."
                    : " Upload your resume in Resume Analyzer to enable resume-specific questions."}
                </p>

                <AssistantChat
                  question={question}
                  setQuestion={setQuestion}
                  messages={messages}
                  loading={chatLoading}
                  error={chatError}
                  onSubmit={handleQuestionSubmit}
                  onSuggestion={(suggestion) => setQuestion(suggestion)}
                />
              </>
            )}

            {activePage === "Resume Analyzer" && (
              <>
                <p>
                  Upload a text-based PDF resume to index it and generate an AI
                  analysis.
                </p>

                <div className="upload-panel">
                  <div className="upload-symbol">PDF</div>
                  <h3>Upload your resume</h3>
                  <p>PDF files up to 10 MB are supported.</p>

                  <label className="primary-button upload-action">
                    {resumeUploading
                      ? "Uploading..."
                      : resumeAnalyzing
                        ? "Analyzing..."
                        : "Choose your PDF resume"}
                    <input
                      type="file"
                      accept=".pdf,application/pdf"
                      hidden
                      onChange={handleResumeUpload}
                      disabled={resumeUploading || resumeAnalyzing}
                    />
                  </label>

                  {resumeFile && (
                    <p className="selected-file">
                      Uploaded: {resumeFile}
                    </p>
                  )}

                  {resumeUploading && (
                    <p className="auth-message" role="status">
                      Uploading and indexing your resume. Please wait...
                    </p>
                  )}

                  {resumeAnalyzing && (
                    <p className="auth-message" role="status">
                      Your resume is indexed. AI analysis is in progress...
                    </p>
                  )}

                  {resumeUploadMessage && (
                    <p className="auth-message auth-success" role="status">
                      {resumeUploadMessage}
                    </p>
                  )}

                  {resumeUploadError && (
                    <p className="auth-message auth-error" role="alert">
                      {resumeUploadError}
                    </p>
                  )}

                  {resumeDocumentId && (
                    <div className="resume-index-details">
                      <p>Indexing details</p>
                      <p>Pages: {resumePages}</p>
                      <p>Text chunks indexed: {resumeChunks}</p>
                      <p>Document ID: {resumeDocumentId}</p>
                    </div>
                  )}
                </div>

                {resumeAnalysis && (
                  <div className="assistant-card resume-analysis-card">
                    <div className="assistant-header">
                      <div className="assistant-title">
                        <div className="assistant-avatar">
                          <span>AI</span>
                        </div>
                        <div>
                          <h3>Resume Analysis</h3>
                          <p>AI-generated feedback based on your PDF</p>
                        </div>
                      </div>
                    </div>

                    <div
                      className="resume-analysis-content"
                      style={{ whiteSpace: "pre-wrap", lineHeight: 1.7 }}
                    >
                      {resumeAnalysis}
                    </div>
                  </div>
                )}

                {resumeDocumentId && (
                  <button
                    className="back-button"
                    onClick={() => setActivePage("AI Career Assistant")}
                  >
                    Ask AI about this resume →
                  </button>
                )}
              </>
            )}

            {(activePage === "Job Analysis" ||
              activePage === "Skill Gap Analysis") && (
              <CareerAnalysis
                activePage={activePage}
                token={token}
                resumeDocumentId={resumeDocumentId}
                API_BASE_URL={API_BASE_URL}
                onNavigate={setActivePage}
              />
            )}

            {activePage !== "AI Career Assistant" &&
              activePage !== "Resume Analyzer" &&
              activePage !== "Job Analysis" &&
              activePage !== "Skill Gap Analysis" &&
              activePage !== "History" &&
              activePage !== "Settings" && (
                <p>
                  This workspace will be connected to the relevant CareerIQ
                  backend functionality.
                </p>
              )}

            <button
              className="back-button"
              onClick={() => setActivePage("Dashboard")}
            >
              ← Back to dashboard
            </button>
          </section>
        )}
      </main>
    </div>
  );
}

export default App;


