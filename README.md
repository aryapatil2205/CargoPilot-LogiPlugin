# CargoPilot-LogiPlugin
CargoPilot
One shipment, one shared workspace, with AI agents that act within
limits.

CargoPilot is an AI-powered logistics collaboration platform designed to
connect exporters, freight forwarders, customs brokers (CHAs), and
transporters through one shared shipment workspace.

It helps reduce repeated data entry, document correction delays, unclear
task ownership, and shipment-status confusion by keeping shipment
information, documents, tasks, milestones, and activity history
together.
1. Project Information
Problem Statement
A single export shipment often moves across disconnected channels such
as email, WhatsApp, Excel files, PDF attachments, and separate business
systems. This can cause:
- The same shipment and invoice information to be entered multiple
  times.
- Document mismatches to be discovered late.
- Delays because nobody clearly owns an exception.
- Exporters having no single place to check cargo status and pending
  work.
Proposed Solution
CargoPilot provides one shared digital workspace for each shipment. All
authorized parties can see the information relevant to their role. AI
agents help read documents, check them against rules, explain issues,
and suggest next actions. Important actions remain under human control.
Users and Benefits
  User                                What CargoPilot provides
  Exporter                            Shipment status, pending items,
task owner, and guest access
without needing a full ERP

  Freight Forwarder                   Validated document set, shipment
tasks, and shared milestone
timeline

  Customs Broker (CHA)                Early checklist visibility and a
filing hold until required
documents are approved
Transporter                         Simple task and milestone view,
with an offline update queue
planned for the mobile experience
Main Features
1. Shared shipment workspace -- One shipment record containing
   parties, documents, milestones, tasks, risk, and history.
2. AI document extraction -- Extracts fields from invoices and
   packing lists, with human confirmation for low-confidence results.
3. Document validation -- Compares documents against configurable
   rules and flags mismatches; it does not edit documents.
4. Exception management -- Explains issues and drafts tasks with an
   owner and deadline; the owner approves the task.
5. Risk scoring -- Provides an advisory risk score based on open
   issues, gaps, and cut-off time. It does not take action.
6. Live shipment timeline -- Shows shipment events in chronological
   order.
7. Role-based access -- Restricts information and actions according
   to each user's role.
8. Verifiable audit trail -- Uses SHA-256 hashes and a hash chain
   to help detect changes to approved documents and recorded events.
Example Demo Shipment
- Shipment ID: SHP-1024
- Route: Mumbai to Hamburg
- Cargo: 500 cartons of garments
- Example validation issues:
  - Invoice weight: 500 kg; packing list weight: 520 kg.
  - Certificate of Origin (CoO) is missing according to the sample
    buyer checklist.
- Expected system response: flag the issues, create a correction task
  for the exporter, and keep CHA filing on hold until the documents
  are approved.
The example values above are seeded demo data, not live shipment
information.
2. Technology Stack
  Layer                   Technology              Purpose
  Frontend                React + Vite            Web application and
role-based views

  Styling                 Tailwind CSS            Responsive user
interface

  Backend                 Python + FastAPI        REST API, login, role
checks, rules, and
event handling

  Database                SQLite for the starter  Stores application
prototype; PostgreSQL   records
can be used later       

  AI service              LLM API                 Document extraction and
issue explanation

  Automation              n8n                     Workflow triggers and
notifications

  File storage            Local uploads folder    Stores uploaded PDFs
for development         and images off-chain

  Trust layer             SHA-256 hash chain      Helps verify document
and event integrity

  Live updates            Server-Sent Events      Streams updates to
(SSE)                   connected clients
App format              PWA                     Mobile-friendly web
experience
Integration Notes
CargoPilot is intended to connect alongside existing logistics systems;
it is not intended to replace Logi-Sys or Live IMPEX.

In the prototype, integrations such as Logi-Sys, Live IMPEX, ICEGATE,
and carrier tracking may be represented by mocked sample data or JSON
payloads. Do not describe these integrations as live unless they have
actually been connected and tested.
AI Agent Responsibilities and Limits
  Agent                   Responsibility          Limit
  Extraction              Extracts invoice and    A person confirms
packing-list fields     results below 0.75
with confidence         confidence

  Validation              Compares documents      Flags issues only;
against configured      never edits a document
rules                   

  Exception               Explains an issue and   Drafts a task; the
proposes the next step  owner approves it
Risk                    Scores risk from open   Advisory only; takes no
issues, gaps, and       action
cut-off time
Trust Layer and Data Handling
The prototype can record SHA-256 hashes of approved document versions,
event type, timestamp, actor role, and the previous record's hash.

Do not put PDFs, images, invoice values, commercial terms, personal
data, or plain shipment/document IDs on a public blockchain. Keep
documents off-chain. A hash can help show that a file has not changed
since it was approved; it does not prove that the document's contents
were correct.
3. Prerequisites
Install the following before setup:
- Node.js LTS (includes npm)
- Python 3.10 or later
- Visual Studio Code (recommended)
- Git (optional)
- Docker Desktop (optional, only if you want to run n8n with Docker)
On Windows, during Python installation, enable Add Python to PATH.

Check that Node.js, npm, and Python are available:
node --version
npm --version
python --version
If the python command is unavailable on Windows, try:
py --version
4. Project Folder Structure
Create this structure as the project grows:
CargoPilot/
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
│
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models/
│   │   ├── routes/
│   │   ├── services/
│   │   ├── agents/
│   │   └── utils/
│   ├── uploads/
│   ├── .env
│   └── requirements.txt
│
├── README.md
└── .gitignore
The folders shown above are the recommended organization. Create the
module files as you implement each feature.
5. Project Setup (Windows PowerShell)
Step 1: Create the root folder
Open PowerShell or the VS Code terminal:
mkdir CargoPilot
cd CargoPilot
Step 2: Create the React + Vite frontend
From inside the CargoPilot folder, run:
npm create vite@latest frontend -- --template react
cd frontend
npm install
npm install axios react-router-dom lucide-react
Install Tailwind CSS and its Vite plugin:
npm install tailwindcss @tailwindcss/vite
Update frontend/vite.config.js to include the Tailwind plugin:
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig({
  plugins: [react(), tailwindcss()],
})
Add this to the top of frontend/src/index.css:
@import "tailwindcss";
Step 3: Create the FastAPI backend
Open a second terminal. Navigate to the root CargoPilot folder,
then run:
cd CargoPilot
mkdir backend
cd backend

python -m venv venv
Activate the virtual environment:
.\venv\Scripts\Activate.ps1
If PowerShell blocks activation, run this command in the current
terminal and try activation again:
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
Install backend packages:
pip install fastapi uvicorn sqlalchemy python-multipart pydantic-settings python-dotenv
Create the application folders and files:
mkdir app
mkdir app\models
mkdir app\routes
mkdir app\services
mkdir app\agents
mkdir app\utils
mkdir uploads

New-Item app\__init__.py
New-Item app\main.py
pip freeze > requirements.txt
Step 4: Add a starter FastAPI application
Paste the following into backend/app/main.py:
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="CargoPilot API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {
        "message": "CargoPilot API is running successfully"
    }

@app.get("/api/shipments")
def get_shipments():
    return {
        "shipment_id": "SHP-1024",
        "origin": "Mumbai",
        "destination": "Hamburg",
        "cargo": "Garments, 500 cartons",
        "status": "Documents under verification"
    }
This is only a starter API to confirm that the backend runs.
Authentication, database persistence, document processing, AI agents,
tasks, live updates, and hash-chain verification must be implemented as
separate modules.
Step 5: Configure environment variables
Create backend/.env:
APP_NAME=CargoPilot
DATABASE_URL=sqlite:///./cargopilot.db
Add API credentials only if an AI provider is selected. Keep real
secrets in .env; never commit them to a public repository.
6. Commands to Run the Project
Run the frontend and backend in two separate terminals.
Terminal 1 -- Start the Backend
cd CargoPilot\backend
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
Backend address:
- API: http://127.0.0.1:8000
- Interactive API documentation: http://127.0.0.1:8000/docs
Terminal 2 -- Start the Frontend
cd CargoPilot\frontend
npm run dev
Frontend address:
- Web application: http://localhost:5173
Keep both terminals running while using the application.
Stop the Development Servers
Press Ctrl + C in each terminal.
7. Optional: Run n8n Automation
n8n is an optional workflow automation service in the proposed
architecture. If Docker Desktop is installed and running, open another
terminal and run:
docker volume create n8n_data
Then start n8n:
docker run -it --rm `
  --name n8n `
  -p 5678:5678 `
  -v n8n_data:/home/node/.n8n `
  docker.n8n.io/n8nio/n8n
Open n8n at:

http://localhost:5678

Use n8n for workflow orchestration and notifications. Keep application
permissions and business rules in the backend.
8. Development Roadmap
Build and test the core workflow before adding optional features.
  Order                   Module                  Expected result
  1                       Authentication and      Users can sign in with
roles                   role-based permissions

  2                       Shipment management     Create and view a
shipment

  3                       Document upload         Upload invoice and
packing list

  4                       AI extraction           Extract document fields
and confidence

  5                       Validation              Flag mismatches and
missing documents

  6                       Exception tasks         Assign an owner and
deadline

  7                       Filing hold             Prevent the CHA filing
step until approval

  8                       Timeline                Show shipment events in
order

  9                       Hash-chain verification Verify recorded hashes
10                      Notifications and       Add n8n workflows and
integrations            connector integrations
Suggested Team Responsibilities
For a four-member team:
1. Frontend and UX: Dashboards, shipment room, and mobile task
   view.
2. Backend and roles: API, access rules, event log, and live
   updates.
3. AI and sample data: Document extraction, rule checks, and test
   documents.
4. Automation, trust, and demo: n8n workflows, hash chain,
   presentation, and backup demo.
9. Troubleshooting
npm is not recognized
Install Node.js LTS, close and reopen PowerShell, and check:
node --version
npm --version
python is not recognized
Try the Windows Python launcher:
py --version
py -m venv venv
PowerShell does not allow virtual environment activation
Run:
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
Could not import module "app.main"
Check that you are in the backend directory, that
backend/app/main.py exists, and that backend/app/__init__.py exists.
Then run:
uvicorn app.main:app --reload --port 8000
Frontend cannot connect to backend
Make sure the backend is running at http://127.0.0.1:8000 and the
frontend is running at http://localhost:5173. Check the browser
console and the API URL used by the frontend.
Port is already in use
Stop the other process using that port, or run the backend on another
port:
uvicorn app.main:app --reload --port 8001
If you change the frontend or backend port, update the API URL and CORS
configuration accordingly.