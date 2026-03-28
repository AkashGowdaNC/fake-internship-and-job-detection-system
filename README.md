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

## Step-by-Step Installation and Setup Guide

Follow these detailed steps carefully to set up the ShieldJob system on your local machine.

### Phase 1: Clone the Repository
1. Open your terminal or command prompt.
2. Clone the repository to your local machine using git:
   ```bash
   git clone https://github.com/AkashGowdaNC/fake-internship-and-job-detection-system.git
   ```
3. Navigate into the cloned project directory:
   ```bash
   cd fake-internship-and-job-detection-system
   ```

### Phase 2: Backend Setup
The backend is a Python API that powers the analysis pipeline.

1. Navigate to the `backend` directory from the root project folder:
   ```bash
   cd backend
   ```
2. Create an isolated Python virtual environment to manage dependencies:
   * **Windows:**
     ```bash
     python -m venv venv
     ```
   * **macOS/Linux:**
     ```bash
     python3 -m venv venv
     ```
3. Activate the newly created virtual environment:
   * **Windows:**
     ```bash
     venv\Scripts\activate
     ```
   * **macOS/Linux:**
     ```bash
     source venv/bin/activate
     ```
4. Install all the required Python packages from the `requirements.txt` file (if provided) or manually as needed:
   ```bash
   pip install -r requirements.txt
   ```
5. Ensure your environment variables or any necessary API keys (like gemini API keys if any) are set up in a `.env` file within the `backend` folder.
6. Start the backend server:
   ```bash
   python app.py
   ```
   *The server should now be running locally, typically on port 5000 (e.g., `http://localhost:5000`). Keep this terminal open and running!*

### Phase 3: Browser Extension Setup
The extension acts as the user interface, injecting into job portals.

1. Open a Chromium-based browser (Google Chrome, Microsoft Edge, Brave, etc.).
2. Type `chrome://extensions/` into the URL address bar and press **Enter**.
3. Look at the top right corner of the Extensions page and toggle **Developer mode** to **ON**.
4. In the new options that appear at the top-left, click on the **"Load unpacked"** button.
5. In the file dialog that opens, navigate to your cloned repository folder (`fake-internship-and-job-detection-system`) and select the `extension` folder inside it. 
6. Click **Select Folder**. The ShieldJob extension should now appear in your list of active extensions.
7. Click the "puzzle piece" icon in your browser toolbar and "pin" ShieldJob to make it visible.

## Usage Guide (Step-by-Step)


1.  Ensure the backend server is running (typically on `http://localhost:5000`).
2.  Install and enable the ShieldJob browser extension.
3.  Navigate to a job listing on LinkedIn (`https://www.linkedin.com/jobs/*`) or Naukri (`https://www.naukri.com/*`).
4.  The extension will automatically analyze the page content and interact with the backend to calculate a risk score.
5.  Click the ShieldJob extension icon in the toolbar, or view any injected UI elements on the job page to see the results.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

[Add License Information Here]
