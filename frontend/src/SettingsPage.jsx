function formatAccountDate(value) {
  if (!value) return "Not available";

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return "Not available";
  }

  return date.toLocaleDateString("en-IN", {
    day: "numeric",
    month: "long",
    year: "numeric",
  });
}

function SettingsPage({ user, onLogout }) {
  return (
    <section className="settings-page">
      <div className="settings-intro">
        <h2>Account settings</h2>
        <p>View your CareerIQ account information and manage your session.</p>
      </div>

      <div className="settings-card">
        <div className="settings-card-heading">
          <div className="settings-icon">A</div>
          <div>
            <h3>Account information</h3>
            <p>Your registered account details</p>
          </div>
        </div>

        <div className="settings-details">
          <div className="settings-detail">
            <span>Email address</span>
            <strong>{user?.email || "Not available"}</strong>
          </div>

          <div className="settings-detail">
            <span>Account created</span>
            <strong>{formatAccountDate(user?.created_at)}</strong>
          </div>
        </div>
      </div>

      <div className="settings-card">
        <div className="settings-card-heading">
          <div className="settings-icon">S</div>
          <div>
            <h3>Security and session</h3>
            <p>Information about your current session</p>
          </div>
        </div>

        <div className="settings-security">
          <span className="settings-status-dot" />
          <div>
            <strong>Authenticated session</strong>
            <p>You are signed in to your CareerIQ account.</p>
          </div>
        </div>

        <button
          type="button"
          className="settings-logout"
          onClick={onLogout}
        >
          Log out of CareerIQ
        </button>
      </div>

      <p className="settings-note">
        Profile editing and password management are not currently available
        in this version of CareerIQ.
      </p>
    </section>
  );
}

export default SettingsPage;
