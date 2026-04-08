// =============================================================================
// LoginScreen — Login & Registration Form
// =============================================================================
// A single component that handles both login and registration. The user
// toggles between the two modes with the "Sign up" / "Log in" link at
// the bottom.
//
// How the data flows:
//   1. User fills in the form and clicks submit
//   2. handleSubmit sends a POST request to /api/login or /api/register
//   3. The backend validates credentials and returns a JWT + user info
//   4. We call onAuth (passed from App) to save the token and update state
//   5. App re-renders and shows the welcome screen instead of this form
// =============================================================================

import { FormEvent, useState } from "react";

// TypeScript interface for the user data we get back from the API.
interface User {
  id: number;
  email: string;
  name: string;
}

// Props this component receives from its parent (App).
// onAuth is a callback function that App uses to handle successful login.
interface Props {
  onAuth: (token: string, user: User) => void;
}

export default function LoginScreen({ onAuth }: Props) {
  // Form state — each input field is backed by a piece of state.
  // This is called "controlled components" in React: React owns the input
  // values, and we update them via onChange handlers.
  const [isRegister, setIsRegister] = useState(false); // Toggle login vs register mode
  const [email, setEmail] = useState("");
  const [name, setName] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");              // Error message from the API
  const [submitting, setSubmitting] = useState(false);  // Disable button while request is in flight

  async function handleSubmit(e: FormEvent) {
    // Prevent the browser's default form submission (which would reload the page).
    e.preventDefault();
    setError("");
    setSubmitting(true);

    // Choose the right endpoint based on whether we're registering or logging in.
    const endpoint = isRegister ? "/api/register" : "/api/login";

    // Build the request body. Registration needs the name field; login doesn't.
    const body = isRegister
      ? { email, name, password }
      : { email, password };

    try {
      // Send the request to our backend API.
      // The URL starts with /api/ which nginx routes to the FastAPI backend.
      const res = await fetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" }, // Tell the server we're sending JSON
        body: JSON.stringify(body), // Convert the JS object to a JSON string
      });

      // Parse the JSON response body.
      const data = await res.json();

      // If the server returned an error (4xx/5xx status code), show it.
      // FastAPI returns errors as { "detail": "Error message" }.
      if (!res.ok) {
        setError(data.detail || "Something went wrong");
        return;
      }

      // Success! Pass the token and user info up to App.
      onAuth(data.access_token, data.user);
    } catch {
      // Network error — the server is probably down.
      setError("Could not reach the server");
    } finally {
      // Re-enable the submit button whether the request succeeded or failed.
      setSubmitting(false);
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-gray-950 px-4">
      <div className="w-full max-w-sm">
        <h1 className="mb-8 text-center text-3xl font-bold text-white">
          Delta-v
        </h1>

        {/* onSubmit fires when the user clicks the button or presses Enter */}
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm text-gray-400">Email</label>
            <input
              type="email"
              required                               // Browser-level validation
              value={email}                           // Controlled by React state
              onChange={(e) => setEmail(e.target.value)} // Update state on every keystroke
              className="mt-1 w-full rounded-lg border border-gray-700 bg-gray-900 px-3 py-2 text-white placeholder-gray-500 focus:border-blue-500 focus:outline-none"
            />
          </div>

          {/* The name field only appears in registration mode.
              In React, {condition && <element>} renders the element only when
              the condition is true. */}
          {isRegister && (
            <div>
              <label className="block text-sm text-gray-400">Name</label>
              <input
                type="text"
                required
                value={name}
                onChange={(e) => setName(e.target.value)}
                className="mt-1 w-full rounded-lg border border-gray-700 bg-gray-900 px-3 py-2 text-white placeholder-gray-500 focus:border-blue-500 focus:outline-none"
              />
            </div>
          )}

          <div>
            <label className="block text-sm text-gray-400">Password</label>
            <input
              type="password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="mt-1 w-full rounded-lg border border-gray-700 bg-gray-900 px-3 py-2 text-white placeholder-gray-500 focus:border-blue-500 focus:outline-none"
            />
          </div>

          {/* Show error message if the API returned one */}
          {error && (
            <p className="text-sm text-red-400">{error}</p>
          )}

          <button
            type="submit"
            disabled={submitting}  // Prevent double-clicks while the request is in flight
            className="w-full rounded-lg bg-blue-600 py-2 font-medium text-white hover:bg-blue-500 disabled:opacity-50"
          >
            {/* Ternary expression: show different text based on state */}
            {submitting
              ? "..."
              : isRegister
                ? "Create account"
                : "Log in"}
          </button>
        </form>

        {/* Toggle between login and register modes */}
        <p className="mt-6 text-center text-sm text-gray-500">
          {isRegister ? "Already have an account?" : "Don't have an account?"}{" "}
          <button
            onClick={() => {
              setIsRegister(!isRegister); // Flip the mode
              setError("");               // Clear any previous error
            }}
            className="text-blue-400 hover:text-blue-300"
          >
            {isRegister ? "Log in" : "Sign up"}
          </button>
        </p>
      </div>
    </div>
  );
}
