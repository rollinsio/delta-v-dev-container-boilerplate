// =============================================================================
// App — Root Component
// =============================================================================
// This is the top-level component that decides what to show:
//   - If the user is logged in  --> show the welcome screen
//   - If not                    --> show the login screen
//
// Authentication state is managed here and flows down to child components
// via props. The JWT token is stored in localStorage so the user stays
// logged in across page refreshes.
// =============================================================================

import { useEffect, useState } from "react";
import LoginScreen from "./LoginScreen";

// TypeScript interface — defines the shape of a User object.
// This helps catch typos and type errors at compile time.
interface User {
  id: number;
  email: string;
  name: string;
}

export default function App() {
  // useState creates a piece of state and a function to update it.
  // When state changes, React re-renders the component automatically.
  const [user, setUser] = useState<User | null>(null); // null = not logged in
  const [loading, setLoading] = useState(true); // true while checking for existing session

  // useEffect runs code after the component mounts (appears on screen).
  // The empty array [] means "run this once, not on every re-render."
  // Here we check if the user has a saved token from a previous session.
  useEffect(() => {
    const token = localStorage.getItem("token");
    if (!token) {
      setLoading(false);
      return;
    }

    // Validate the saved token by calling the /me endpoint.
    // If the token is expired or invalid, we remove it and show the login screen.
    fetch("/api/me", {
      headers: { Authorization: `Bearer ${token}` },
    })
      .then((res) => {
        if (!res.ok) throw new Error();
        return res.json();
      })
      .then(setUser) // Shorthand for (data) => setUser(data)
      .catch(() => localStorage.removeItem("token")) // Token was bad — clear it
      .finally(() => setLoading(false));
  }, []);

  // Called by LoginScreen after a successful login or registration.
  // Saves the token and updates state so the app switches to the welcome screen.
  function handleAuth(token: string, user: User) {
    localStorage.setItem("token", token);
    setUser(user);
  }

  // Clear the token and reset state to show the login screen.
  function handleLogout() {
    localStorage.removeItem("token");
    setUser(null);
  }

  // Show nothing while we're checking for an existing session.
  // This prevents a brief flash of the login screen on page refresh.
  if (loading) return null;

  // Not logged in — show the login/register form.
  if (!user) return <LoginScreen onAuth={handleAuth} />;

  // Logged in — show the welcome screen.
  // The className strings are Tailwind CSS utility classes:
  //   flex              = display: flex
  //   min-h-screen      = min-height: 100vh (full viewport height)
  //   items-center      = align-items: center (vertical centering)
  //   justify-center    = justify-content: center (horizontal centering)
  //   bg-gray-950       = background-color: a very dark gray
  //   text-4xl          = font-size: 2.25rem
  //   font-bold         = font-weight: 700
  return (
    <div className="flex min-h-screen items-center justify-center bg-gray-950">
      <div className="text-center">
        <h1 className="text-4xl font-bold text-white">Delta-v</h1>
        <p className="mt-4 text-lg text-gray-400">
          Welcome, {user.name}
        </p>
        <button
          onClick={handleLogout}
          className="mt-6 rounded-lg bg-gray-800 px-4 py-2 text-sm text-gray-300 hover:bg-gray-700"
        >
          Log out
        </button>
      </div>
    </div>
  );
}
