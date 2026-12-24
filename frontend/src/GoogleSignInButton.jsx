
import { useEffect, useRef } from "react";

function GoogleSignInButton({ onCredential, disabled = false }) {
  const buttonRef = useRef(null);
  const callbackRef = useRef(onCredential);

  useEffect(() => {
    callbackRef.current = onCredential;
  }, [onCredential]);

  useEffect(() => {
    const clientId = import.meta.env.VITE_GOOGLE_CLIENT_ID;

    if (!clientId || !buttonRef.current) {
      return;
    }

    let attempts = 0;
    let intervalId;

    const initializeGoogle = () => {
      if (!window.google?.accounts?.id || !buttonRef.current) {
        return false;
      }

      window.google.accounts.id.initialize({
        client_id: clientId,
        callback: (response) => {
          if (response.credential) {
            callbackRef.current(response.credential);
          }
        },
      });

      buttonRef.current.innerHTML = "";

      window.google.accounts.id.renderButton(buttonRef.current, {
        theme: "outline",
        size: "large",
        shape: "rectangular",
        text: "continue_with",
        width: 320,
        logo_alignment: "left",
      });

      return true;
    };

    if (!initializeGoogle()) {
      intervalId = window.setInterval(() => {
        attempts += 1;

        if (initializeGoogle() || attempts >= 100) {
          window.clearInterval(intervalId);
        }
      }, 100);
    }

    return () => {
      if (intervalId) {
        window.clearInterval(intervalId);
      }
    };
  }, []);

  return (
    <div
      ref={buttonRef}
      className="google-signin-container"
      aria-label="Continue with Google"
      aria-disabled={disabled}
      style={{
        opacity: disabled ? 0.6 : 1,
        pointerEvents: disabled ? "none" : "auto",
      }}
    />
  );
}

export default GoogleSignInButton;
