# NADRA Citizen Management System

A complete citizen management web application built as a **university
Data Structures project**. It demonstrates real, working implementations
of core data structures and algorithms inside a realistic government
service-centre system.

> **Disclaimer:** This is a student project using **fictional demo data
> only**. It is **not affiliated with NADRA** and never connects to any
> real NADRA system or database.

## Features

- **Dashboard** — live statistics computed from stored records
- **Citizen Registration** — full validation and duplicate CNIC prevention
- **Citizen Directory & Profile** — view, update and delete records
- **Citizen Search** — Linear Search and Binary Search with comparisons/steps
- **Family Tree** — parent-child relationships displayed as a tree
- **Token Queue** — real-world priority: Emergency first, then
  Senior/Disabled, then Normal tokens in FIFO order, with token history
- **Undo System** — reverse add/update/delete operations (Stack, LIFO)
- **Reports & Statistics** — totals, gender, families, age groups, tokens
- **About Developer** — developer profile and how the system was created

## Data Structures Used

| Structure | Where it is used | File |
|---|---|---|
| Singly Linked List | Managing citizen records | `backend/data_structures/linked_list.py` |
| Queue (FIFO) | Normal service tokens | `backend/data_structures/queue.py` |
| Priority Queue (binary heap) | Emergency / Senior / Disabled token priority | `backend/data_structures/priority_queue.py` |
| Stack (LIFO) | Undo add / update / delete | `backend/data_structures/stack.py` |
| Tree | Family relationships (DFS pre-order, BFS level-order) | `backend/data_structures/tree.py` |
| Linear & Binary Search | Citizen search with comparisons and steps | `backend/data_structures/searching.py` |
| Bubble, Selection, Insertion, Merge, Quick Sort | Sorting citizens, with comparisons/swaps/steps | `backend/data_structures/sorting.py` |

Every data-structure file is documented with time/space complexity notes.

## How to Run

Python 3.10 or newer is required. No manual setup is needed — the
launcher creates the virtual environment and installs requirements
automatically on the first run.

### Option 1 — Windows (easiest)

Double-click **`run.bat`**.

- First run: it automatically creates `venv` and installs requirements.
- Every run after that: it starts directly, with no setup.
- It prints: `Your link is ready: http://localhost:8000`

### Option 2 — VS Code / Terminal (any operating system)

Open the project folder in VS Code and run **`main.py`**, or:

```bash
python main.py
```

The launcher automatically creates `venv` if it does not exist, installs
`requirements.txt` if needed, starts the application, and prints:

```
Application is starting...
Your link is ready: http://localhost:8000
```

Open the link in your browser. Press `Ctrl+C` to stop.
To use another port: set the `PORT` environment variable
(e.g. `PORT=9000 python main.py`).

> The backend uses only the Python standard library
> (`http.server` + `sqlite3`), so `requirements.txt` has no external
> packages. On first run a SQLite database (`backend/nadra.db`) is
> created automatically with 15 fictional demo citizens.

## Project Structure

```
nadra-citizen-management-system/
├── main.py                  Launcher: auto venv + requirements + start
├── run.bat                  Windows one-click launcher
├── requirements.txt         Python dependencies (stdlib only)
├── .gitignore               Git ignore rules (venv, db, caches, IDE)
├── README.md                This file
├── frontend/
│   └── index.html           Light-blue glassmorphism web interface
└── backend/
    ├── server.py            REST API + serves the frontend
    ├── database.py          SQLite persistence + fictional seed data
    ├── tests.py             Data-structure test suite (24 tests)
    └── data_structures/     Separate folder: DS concepts/logic (.py files)
        ├── linked_list.py
        ├── queue.py
        ├── priority_queue.py
        ├── stack.py
        ├── tree.py
        ├── searching.py
        └── sorting.py
```

## API Overview

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Web application (frontend) |
| GET | `/api/health` | Server status |
| GET / POST | `/api/citizens` | List / register citizens |
| GET / PUT / DELETE | `/api/citizens/{id}` | Profile / update / delete |
| GET | `/api/search?q=&method=linear\|binary&field=full_name` | Search with steps |
| GET | `/api/citizens-sort?algorithm=quick&field=full_name` | Sort with metrics |
| POST / GET | `/api/tokens` | Generate token / waiting queue |
| POST | `/api/tokens/call-next` | Call highest-priority token |
| GET | `/api/tokens/history` | Served token history |
| GET / POST | `/api/undo` | Undo stack state / undo last operation |
| GET | `/api/families`, `/api/family/{id}/tree` | Families and family tree |
| GET | `/api/reports/stats` | Live statistics from the database |
| GET / POST | `/api/algorithms`, `/api/algorithms/run` | Run sorting/searching algorithms |

Citizen fields: `full_name`, `cnic` (`35202-1234567-1`), `father_name`,
`dob` (`YYYY-MM-DD`), `gender`, `address`, `family_id`, `contact`
(`0300-1234567`), optional `parent_cnic` (builds the family tree).

## Run the Tests

```bash
cd backend
python tests.py
```

Expected result: **24 passed, 0 failed**.

## About Developer

- **Name:** Waseela Batool
- **Roll No:** BSAIM-25-11
- **Department:** Artificial Intelligence
- **University:** University of Layyah
- **Supervisor:** Muhammad Arshad
- **LinkedIn:** https://www.linkedin.com/in/waseela-batool-b22b203ab

## Notes

- The undo stack is in-memory and resets when the server restarts,
  like Ctrl+Z in an application session.
- Waiting tokens are stored in the database and survive restarts.
- This repository is GitHub-ready: `venv/`, databases, caches and IDE
  files are excluded through `.gitignore`.
