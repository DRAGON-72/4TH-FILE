# Mini-Dora Squad Commander

**Mini-Dora Squad Commander** is a lightweight, Doraemon-inspired squad & mission board web app built as a 3-file multi-agent demo. Assign 4D-pocket missions to your Mini-Doras, track mission progress, and keep the squad energized with dorayaki!

## Project Files

This project consists of 3 files:

- [`index.html`](index.html) — Self-contained single-page web application (HTML, CSS, and vanilla JavaScript) with the Mini-Dora squad cards, dorayaki energy system, and interactive mission board.
- [`test_mini_dora.py`](test_mini_dora.py) — Python `unittest` suite that verifies the application's behavior and DOM interactions.
- [`README.md`](README.md) — Project documentation explaining what the app does, how the files fit together, and how to run the app and tests.

## Features

- **3 Mini-Dora Squad Cards**:
  - **Red Mini-Dora** (*Gadget Recon*) — starts at 70% energy, 2 dorayaki eaten.
  - **Blue Mini-Dora** (*Time-Pocket Ops*) — starts at 80% energy, 3 dorayaki eaten.
  - **Yellow Mini-Dora** (*Snack & Morale*) — starts at 60% energy, 1 dorayaki eaten.
- **Feed Dorayaki Energy Boost**: Clicking **Feed Dorayaki** on any squad card increases that Mini-Dora's energy by `+10%` (up to `100%`), increments their dorayaki counter, updates their progress bar and mood label (`Snacky!`, `Ready!`, `Cheerful!`, `Max Dora-Power!`), and plays a short cheer animation.
- **Mission Board (Add, Toggle, Delete, Filter)**:
  - **Add**: Create a new mission (up to 120 characters) and assign it to Red, Blue, or Yellow Mini-Dora. (The board starts with 3 sample missions.)
  - **Toggle**: Use the checkbox on any mission to mark it as done or active.
  - **Delete**: Remove a mission with its **Delete** button.
  - **Filter**: Switch between **All**, **Active**, and **Done** mission views.
- **Live Summary Counts**: The header displays real-time **Total**, **Active**, and **Done** mission counts alongside an accessible live-status announcement bar.

## Running the App

You can run the app in either of two ways:

1. **Open directly in your browser**:
   Open `index.html` directly in any modern web browser.

2. **Serve locally with Python**:
   From the project directory, start a local HTTP server:
   ```bash
   python -m http.server
   ```
   Then open `http://localhost:8000` in your browser.

## Running the Automated Tests

Run the `unittest` suite from the project directory:

```bash
python -m unittest test_mini_dora.py -v
```
