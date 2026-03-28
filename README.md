# ShieldJob: Fake Job and Internship Detection System

ShieldJob is a comprehensive system designed to detect fake job and internship listings in real-time. It consists of a browser extension for seamless integration with popular job portals and a robust backend for analyzing job data using advanced techniques.

## Features

*   **Real-time Detection:** Analyzes job listings on supported platforms as you browse.
*   **Browser Extension:** Includes a Chrome extension (manifest V3) that integrates directly with job portals.
*   **Supported Platforms:** Currently supports LinkedIn and Naukri job listings.
*   **Backend Analysis:** Utilizes a Python-based backend API (`app.py`) for detailed processing and risk assessment.
*   **Modular Pipeline:** The backend features a modular analysis pipeline (NLP, MCA21 checks, review analysis) to comprehensively evaluate job postings.
*   **Detailed Threat Reports:** Generates cyberpunk-themed detailed reports for each analyzed job posting.

## Project Structure

The repository is divided into two main components:

### 1. `extension`
This folder contains the source code for the browser extension.

*   `manifest.json`: Configuration file for the Chrome extension (Manifest V3).
*   `background.js`: Service worker for background tasks.
*   `content/`: Content scripts injected into web pages (LinkedIn, Naukri, and common logic).
*   `popup/`: HTML, CSS, and JS for the extension's popup interface.

### 2. `backend`
This folder contains the Python backend API and analysis pipeline.

*   `app.py`: The main entry point for the backend Flask/FastAPI server.
*   `pipeline/`: Modules for different analysis stages (e.g., NLP extraction, reviews analysis, etc.).
*   `models/`: Data models and database schemas.
*   `routes/`: API endpoint definitions.
*   `templates/`: HTML templates for rendering detailed reports or dashboards.
*   `memory/`: Storage or caching mechanisms.
*   `test_*.py`: Various test scripts for validating different backend components (e.g., NLP, MCA21).

## Installation and Setup

### Extension Setup

1.  Open Chrome or any Chromium-based browser.
2.  Navigate to `chrome://extensions/`.
3.  Enable "Developer mode" in the top right corner.
4.  Click on "Load unpacked" and select the `extension` folder from this repository.

### Backend Setup

1.  Navigate to the `backend` directory.
2.  Create a virtual environment:
    ```bash
    python -m venv venv
    ```
3.  Activate the virtual environment.
4.  Install the necessary dependencies (ensure you have a `requirements.txt` or install manually based on `app.py`).
5.  Run the application:
    ```bash
    python app.py
    ```

## Usage

1.  Ensure the backend server is running (typically on `http://localhost:5000`).
2.  Install and enable the ShieldJob browser extension.
3.  Navigate to a job listing on LinkedIn (`https://www.linkedin.com/jobs/*`) or Naukri (`https://www.naukri.com/*`).
4.  The extension will automatically analyze the page content and interact with the backend to calculate a risk score.
5.  Click the ShieldJob extension icon in the toolbar, or view any injected UI elements on the job page to see the results.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

[Add License Information Here]
