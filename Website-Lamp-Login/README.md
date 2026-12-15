# Interactive Lamp Login Page

An interactive, playful login screen built with pure HTML, CSS, and Vanilla JavaScript. Pull the desk lamp's cord to illuminate the room, reveal floating fireflies, and try to catch the runaway login button.

🔗 **Live Demo:** [https://luczkadam.github.io/Animation/Website-Lamp-Login/](https://luczkadam.github.io/Animation/Website-Lamp-Login/)

## Features

- **Interactive Desk Lamp:** Click or press `Enter`/`Space` on the SVG pull cord to toggle the warm light cone and reveal the login card.
- **Synthesized Sound Effects:** Generates a realistic mechanical switch click using the browser's built-in **Web Audio API** (no external audio files required).
- **Ambient Fireflies:** Dynamically generated glowing particles (`span.firefly`) drifting smoothly across the background when the light is turned on.
- **Runaway "Sign In" Button:** Attached to an elastic SVG tether, the submit button dodges the cursor until both the username and password fields are filled.
- **Mock Authentication Feedback:** Submitting any credentials triggers a card shake animation and displays an `"Incorrect username or password."` alert.

## Project Structure

```text
Website-Lamp-Login/
├── index.html   # Page markup, SVG lamp, and login form
├── style.css    # Dark/warm lighting themes, animations, and responsive layout
└── script.js    # Lamp toggle, Web Audio API sound, fireflies, and runaway button logic
