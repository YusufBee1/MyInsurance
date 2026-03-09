# MyInsurance: Zero-Retention InsurTech Engine

[![Repository](https://img.shields.io/badge/GitHub-Repository-181717?style=flat-square&logo=github)](https://github.com/YusufBee1/MyInsurance)

MyInsurance is a high-speed, privacy-first web application designed to solve a critical user pain point: missing insurance renewal windows. By extracting policy data instantly and destroying the file immediately, it builds user trust while generating highly qualified leads for agents.

## ⚡ The Architecture

This MVP was built for speed, privacy, and automated execution.

* **Backend:** **FastAPI** for asynchronous, high-performance API routing.
* **Database:** **SQLite** & **SQLAlchemy** (ORM) for lightweight, reliable data handling.
* **Authentication:** Frictionless **Magic Links** (Zero-password architecture).
* **Email Infrastructure:** **Resend API** for high-deliverability transactional emails.
* **Background Jobs:** **APScheduler** running daily cron jobs to trigger alerts 20 days prior to renewal.
* **Frontend:** **Jinja2** templating paired with **Tailwind CSS** for a glassmorphic, dark-mode UI.

## 🛡️ Zero-Retention Document Parsing

Most applications write user uploads to disk, creating a massive liability and privacy concern. MyInsurance operates on a strict **Zero-Retention Policy**:
1. The user uploads a PDF Declarations page.
2. The file is read entirely in-memory using `pdfplumber` and `io.BytesIO`.
3. Regex pipelines extract the exact renewal date.
4. The memory stream is closed, vaporizing the document instantly. **Nothing is ever saved to the server.**

## 🚀 Local Setup

To run this application locally:

1. Clone the repository:
   ```bash
   git clone [https://github.com/YusufBee1/MyInsurance.git](https://github.com/YusufBee1/MyInsurance.git)
   cd MyInsurance
   Activate a virtual environment:

Bash

python -m venv venv
source venv/bin/activate  # On Windows: .\venv\Scripts\activate
Install dependencies:

Bash

pip install -r requirements.txt
Configure your environment:
Create a .env file in the root directory and add your Resend API key:

Plaintext

RESEND_API_KEY=your_api_key_here
Launch the FastAPI server:

Bash

uvicorn main:app --reload
Access the vault at http://localhost:8000