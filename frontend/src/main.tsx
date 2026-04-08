// =============================================================================
// Application Entry Point
// =============================================================================
// This is the first file that runs when the app loads in the browser.
// It finds the <div id="root"> in index.html and renders our React app into it.
//
// StrictMode is a development helper that:
//   - Warns about unsafe lifecycle methods
//   - Detects unexpected side effects (by running effects twice in dev)
//   - Highlights potential problems in your code
// It has no effect in production builds.
// =============================================================================

import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import "./index.css"; // Import Tailwind CSS — must be imported somewhere to take effect
import App from "./App";

// The "!" after getElementById tells TypeScript "I know this element exists,
// trust me." Without it, TS would complain that the element could be null.
createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
