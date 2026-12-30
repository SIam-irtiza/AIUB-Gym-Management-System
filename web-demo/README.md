# AIUB Gym Management System — Web Demo

An interactive browser adaptation of [Johayer Irtiza Bhuiyan's Python/Tkinter desktop project](https://github.com/SIam-irtiza/AIUB-Gym-Management-System).

## Features
Dashboard, member registration and editing, attendance check-in/out, payment management with printable demo receipts, slot allocations, trainer and equipment management, CSV reports, and gym preferences.

The sample records are fictional. All changes are stored in the visitor's browser using localStorage; there is no server database or production authentication. This web demo is separate from the original Python application.

## Run locally
Open `index.html` in a modern browser, or serve the folder using `python -m http.server 8000`.

## Deploy
Import this repository into Vercel, choose the **Other** framework preset, and leave the build command disabled (static HTML/CSS/JavaScript). No environment variables are needed.
