# Medical Bill Verification Assistant

The Medical Bill Verification Assistant is a beginner-friendly [Google Agent Development Kit (ADK)](https://google.github.io/adk-docs/) demo. It acts as an empathetic assistant that helps patients understand whether the tests performed at a hospital are appropriate for their condition and whether the charges on their medical bill are reasonable.

## Features

- A single ADK agent (`root_agent` named `medical_bill_checker`).
- Tools to verify test necessity against specific diseases.
- Tools to analyze bill pricing and compare charged amounts against standard price limits.
- Tools to generate a comprehensive medical bill report.
- A built-in disclaimer ensuring the bot does not provide medical or legal advice.

## Project structure

```text
.
├── helpdesk_agent/
│   ├── __init__.py
│   └── agent.py
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

Local credentials, virtual environments, Python caches, and ADK session data are excluded from Git.

## Prerequisites

- **Python 3.10+**
- **A Google AI Studio API key** — Required for the Gemini model. Get one at [AI Studio](https://aistudio.google.com/).
- **Git**

## Setup

1. **Clone the repository and enter its directory.**
   ```bash
   git clone <your-repository-url>
   cd <repository-directory>
   ```

2. **Create and activate a virtual environment.**
   macOS/Linux:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```
   Windows PowerShell:
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

3. **Install the dependencies.**
   ```bash
   python -m pip install -r requirements.txt
   ```

4. **Create your local environment file.**
   macOS/Linux:
   ```bash
   cp .env.example .env
   ```
   Windows PowerShell:
   ```powershell
   Copy-Item .env.example .env
   ```

5. **Configure your API Key.**
   Edit `.env` and provide your Google AI Studio API key (`GOOGLE_API_KEY`). Ensure your API key has sufficient quota (if you hit quota limits, consider using a lighter model like `gemini-2.0-flash-lite`).

## Run the agent

From the repository root, with the virtual environment active, run:

```bash
adk web
```

This starts a local web server (usually at `http://localhost:8000`). Open it in your browser and select the `medical_bill_checker` agent to interact with it.

## Example prompts

- "I was diagnosed with dengue and the hospital did a CBC and an MRI. Are these necessary?"
- "The hospital charged me 1500 for a Dengue NS1 test. Is that a fair price?"
- "Can you review my medical bill for Dengue Fever? They did a CBC (charged 600) and Dengue Antibodies (charged 1200)."

## How it works

[`helpdesk_agent/agent.py`](helpdesk_agent/agent.py) defines the agent and the tools:

- `check_test_necessity`: Checks if tests are standard/expected for a given disease.
- `check_bill_pricing`: Checks whether the billed items are priced within typical limits.
- `generate_bill_report`: Consolidates the necessity and pricing checks into a summary report with recommended action points.

The agent is instructed to ground every answer in tool output, never guess medical information, and remind patients that the output is not medical advice.

## Security

Keep API keys and cloud credentials only in your local `.env` file. Do not commit this file to version control.
