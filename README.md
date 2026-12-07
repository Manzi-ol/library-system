# Library Desk

> Project #77 - [Manzi's 100 GitHub Projects Roadmap](https://github.com/Manzi-ol)

A small library manager: catalogue, members, borrow and return, availability and an overdue list.

## Features

- Book catalogue with copies and availability
- Member directory
- Borrow with a 14-day due date
- Return a book
- Overdue list based on the due date

## Run

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate      # macOS / Linux
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000. Data is stored in `app.db` (SQLite) next to the code.

## Routes

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/` | Dashboard |
| GET | `/t/books/` | List Books |
| GET/POST | `/t/books/new` | Create Book |
| GET/POST | `/t/books/<id>/edit` | Edit Book |
| POST | `/t/books/<id>/delete` | Delete Book |
| GET | `/t/members/` | List Members |
| GET/POST | `/t/members/new` | Create Member |
| GET/POST | `/t/members/<id>/edit` | Edit Member |
| POST | `/t/members/<id>/delete` | Delete Member |
| GET | `/t/loans/` | List Loans |
| GET/POST | `/t/loans/new` | Create Loan |
| GET/POST | `/t/loans/<id>/edit` | Edit Loan |
| POST | `/t/loans/<id>/delete` | Delete Loan |
| GET | `/catalog` | Catalogue |
| POST | `/borrow` | Borrow |
| POST | `/loans/<id>/return` | Return |
| GET | `/overdue` | Overdue list |

## Test

```bash
python -m unittest -v
```

## Layout

| File | Purpose |
|------|---------|
| `app.py` | App spec, custom routes and business rules |
| `kit.py` | Shared dashboard, CRUD screens, validation and UI |
| `test_app.py` | Tests |
| `requirements.txt` | Flask |

## How it works

Availability is `copies - active loans`. Borrowing re-checks that number on the server and sets a 14-day due date; returning stamps today's date, which immediately frees the copy.

---

Built by [Manzi](https://github.com/Manzi-ol) - Phase 4: Full Stack & Impact.

## Deploy

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/Manzi-ol/library-system)

The repo ships a `render.yaml` blueprint, a `Procfile`, and a `Dockerfile`, so it can run on any container host:

```bash
docker build -t library-system .
docker run -p 8000:8000 -e PORT=8000 library-system
```
