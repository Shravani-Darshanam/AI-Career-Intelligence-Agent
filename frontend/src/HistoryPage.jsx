import { useCallback, useEffect, useState } from "react";

async function readApiResponse(response) {
  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(
      data.detail || data.message || `Request failed (${response.status}).`
    );
  }

  return data;
}

function HistoryPage({ token, API_BASE_URL, onOpenConversation }) {
  const [conversations, setConversations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [openingId, setOpeningId] = useState("");
  const [deletingId, setDeletingId] = useState("");

  const loadConversations = useCallback(async () => {
    if (!token) {
      setError("Please sign in to view your conversation history.");
      setLoading(false);
      return;
    }

    setLoading(true);
    setError("");

    try {
      const response = await fetch(`${API_BASE_URL}/conversations`, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      const data = await readApiResponse(response);
      setConversations(data.conversations || []);
    } catch (err) {
      setError(err.message || "Unable to load conversation history.");
    } finally {
      setLoading(false);
    }
  }, [token, API_BASE_URL]);

  useEffect(() => {
    loadConversations();
  }, [loadConversations]);

  const handleOpen = async (threadId) => {
    setOpeningId(threadId);
    setError("");

    try {
      const response = await fetch(
        `${API_BASE_URL}/conversations/${encodeURIComponent(threadId)}`,
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      const data = await readApiResponse(response);

      const normalizedMessages = (data.messages || []).map((message) => ({
        role:
          message.role === "human"
            ? "user"
            : message.role === "ai"
              ? "assistant"
              : message.role,
        content: message.content,
      }));

      onOpenConversation(threadId, normalizedMessages);
    } catch (err) {
      setError(err.message || "Unable to open this conversation.");
    } finally {
      setOpeningId("");
    }
  };

  const handleDelete = async (threadId) => {
    const confirmed = window.confirm(
      "Delete this conversation permanently? This action cannot be undone."
    );

    if (!confirmed) return;

    setDeletingId(threadId);
    setError("");

    try {
      const response = await fetch(
        `${API_BASE_URL}/conversations/${encodeURIComponent(threadId)}`,
        {
          method: "DELETE",
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      await readApiResponse(response);

      setConversations((previous) =>
        previous.filter((conversation) => conversation.thread_id !== threadId)
      );
    } catch (err) {
      setError(err.message || "Unable to delete this conversation.");
    } finally {
      setDeletingId("");
    }
  };

  return (
    <section className="history-page">
      <div className="history-heading">
        <div>
          <h2>Your conversations</h2>
          <p>Revisit previous conversations and continue where you left off.</p>
        </div>

        <button
          type="button"
          className="back-button history-refresh"
          onClick={loadConversations}
          disabled={loading}
        >
          {loading ? "Refreshing..." : "Refresh"}
        </button>
      </div>

      {error && (
        <div className="auth-message auth-error" role="alert">
          {error}
        </div>
      )}

      {loading && (
        <p className="history-status" role="status">
          Loading your conversations...
        </p>
      )}

      {!loading && !error && conversations.length === 0 && (
        <div className="history-empty">
          <div className="placeholder-orb">H</div>
          <h3>No conversations yet</h3>
          <p>
            Your AI Career Assistant conversations will appear here after you
            start chatting.
          </p>
        </div>
      )}

      {!loading && conversations.length > 0 && (
        <div className="history-list">
          {conversations.map((conversation) => {
            const threadId = conversation.thread_id;

            return (
              <article className="history-item" key={threadId}>
                <div className="history-item-content">
                  <h3>Career Assistant Conversation</h3>
                  <p className="history-preview">
                    {conversation.last_message || "No message preview available."}
                  </p>
                  <span className="history-count">
                    {conversation.message_count} messages
                  </span>
                </div>

                <div className="history-actions">
                  <button
                    type="button"
                    className="primary-button"
                    onClick={() => handleOpen(threadId)}
                    disabled={Boolean(openingId || deletingId)}
                  >
                    {openingId === threadId ? "Opening..." : "Open"}
                  </button>

                  <button
                    type="button"
                    className="back-button history-delete"
                    onClick={() => handleDelete(threadId)}
                    disabled={Boolean(openingId || deletingId)}
                  >
                    {deletingId === threadId ? "Deleting..." : "Delete"}
                  </button>
                </div>
              </article>
            );
          })}
        </div>
      )}
    </section>
  );
}

export default HistoryPage;
