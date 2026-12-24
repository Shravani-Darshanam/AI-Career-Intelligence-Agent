
import { useState } from "react";
import GoogleSignInButton from "./GoogleSignInButton";
import "./App.css";

const API_BASE_URL = "http://127.0.0.1:8000";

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

function AuthScreen({ onAuthenticated }) {
  const [mode, setMode] = useState("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [googleLoading, setGoogleLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  // Google authentication
  const handleGoogleCredential = async (credential) => {
    setError("");
    setSuccess("");
    setGoogleLoading(true);

    try {
      const googleResponse = await fetch(`${API_BASE_URL}/auth/google`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ credential }),
      });

      const googleData = await googleResponse.json();

      if (!googleResponse.ok) {
        throw new Error(
          googleData.detail || "Google sign-in failed. Please try again."
        );
      }

      const token = googleData.access_token;

      if (!token) {
        throw new Error("The server did not return an access token.");
      }

      const profileResponse = await fetch(`${API_BASE_URL}/auth/me`, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      const profileData = await profileResponse.json();

      if (!profileResponse.ok) {
        throw new Error(
          profileData.detail || "Could not retrieve your account."
        );
      }

      onAuthenticated(token, profileData.user);
    } catch (err) {
      setError(
        err.message || "Unable to sign in with Google. Please try again."
      );
    } finally {
      setGoogleLoading(false);
    }
  };

  // Email/password login and registration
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
        const registerResponse = await fetch(
          `${API_BASE_URL}/auth/register`,
          {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
            },
            body: JSON.stringify({
              email: normalizedEmail,
              password,
            }),
          }
        );

        const registerData = await registerResponse.json();

        if (!registerResponse.ok) {
          throw new Error(
            registerData.detail || "Registration failed. Please try again."
          );
        }

        setMode("login");
        setPassword("");
        setSuccess("Account created successfully. Please log in.");
        return;
      }

      const loginResponse = await fetch(`${API_BASE_URL}/auth/login`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          email: normalizedEmail,
          password,
        }),
      });

      const loginData = await loginResponse.json();

      if (!loginResponse.ok) {
        throw new Error(loginData.detail || "Login failed.");
      }

      const token = loginData.access_token;

      if (!token) {
        throw new Error("The server did not return an access token.");
      }

      const profileResponse = await fetch(`${API_BASE_URL}/auth/me`, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      const profileData = await profileResponse.json();

      if (!profileResponse.ok) {
        throw new Error(
          profileData.detail || "Could not retrieve your account."
        );
      }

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

function App() {
  const [token, setToken] = useState("");
  const [user, setUser] = useState(null);
  const [activePage, setActivePage] = useState("Dashboard");
  const [resumeFile, setResumeFile] = useState("");
  const [question, setQuestion] = useState("");

  const handleAuthenticated = (accessToken, authenticatedUser) => {
    setToken(accessToken);
    setUser(authenticatedUser);
    setActivePage("Dashboard");
  };

  const handleLogout = () => {
    setToken("");
    setUser(null);
    setActivePage("Dashboard");
    setResumeFile("");
    setQuestion("");
  };

  const handleQuestionSubmit = (event) => {
    event.preventDefault();

    if (!question.trim()) return;

    setActivePage("AI Career Assistant");
  };

  const handleResumeUpload = (event) => {
    const file = event.target.files?.[0];

    if (!file) return;

    if (file.type !== "application/pdf") {
      alert("Please select a PDF file.");
      event.target.value = "";
      return;
    }

    setResumeFile(file.name);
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
                <strong>{resumeFile ? "Selected" : "Not uploaded"}</strong>
                <p title={resumeFile}>
                  {resumeFile || "Upload your resume to get started"}
                </p>
                <div className="stat-line">
                  <span style={{ width: resumeFile ? "100%" : "12%" }} />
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

              <div className="suggestion-list">
                <button
                  onClick={() =>
                    setQuestion(
                      "How should I prepare for a software developer role?"
                    )
                  }
                >
                  How should I prepare for a software developer role?
                </button>

                <button
                  onClick={() =>
                    setQuestion("What skills should I learn next?")
                  }
                >
                  What skills should I learn next?
                </button>
              </div>

              <form className="assistant-form" onSubmit={handleQuestionSubmit}>
                <input
                  type="text"
                  value={question}
                  onChange={(event) => setQuestion(event.target.value)}
                  placeholder="Ask anything about your career..."
                  aria-label="Ask your career assistant"
                />
                <button type="submit" aria-label="Send question">
                  →
                </button>
              </form>

              <p className="assistant-note">
                Authentication connected. AI responses will be connected next.
              </p>
            </section>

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
            <p>
              This workspace is being prepared. Its functionality will be
              connected to the AI Career Intelligence Agent backend.
            </p>

            {activePage === "Resume Analyzer" && (
              <div className="upload-panel">
                <div className="upload-symbol">PDF</div>
                <h3>Upload your resume</h3>
                <p>Select a PDF file to get started.</p>
                <label className="primary-button upload-action">
                  Choose your PDF resume
                  <input
                    type="file"
                    accept=".pdf,application/pdf"
                    hidden
                    onChange={handleResumeUpload}
                  />
                </label>
                {resumeFile && (
                  <p className="selected-file">Selected: {resumeFile}</p>
                )}
              </div>
            )}

            {activePage === "AI Career Assistant" && (
              <form
                className="assistant-form placeholder-form"
                onSubmit={handleQuestionSubmit}
              >
                <input
                  value={question}
                  onChange={(event) => setQuestion(event.target.value)}
                  placeholder="Ask anything about your career..."
                  aria-label="Ask your career assistant"
                />
                <button type="submit" aria-label="Send question">
                  →
                </button>
              </form>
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
