# Digital Marketplace Management System (DMMS)

Software Engineering PBL (Project-Based Learning) project
II Year B.Tech I Sem, CSE (AI&ML) - Vasireddy Venkatadri International Technological University (VVITU), 2026-27
Supervisor: Dr. Mahammad Firose Shaik, Associate Professor

DMMS is a web-based marketplace where sellers list products, buyers search, order and pay online, and delivery partners, support staff, finance officers and administrators manage the rest of the buying and selling cycle through role-based access.

## Repository contents

| Folder / file | Description |
|---|---|
| `docs/DMMS_Project_Report.pdf` | PBL project documentation (report) |
| `docs/DMMS_Presentation.pptx` | Project presentation (PPT) |
| `src/models.py` | Database models (10 tables from the report) |
| `src/app.py` | Flask REST API code snippets: auth, catalog, orders, payment, delivery, reviews |
| `src/requirements.txt` | Python dependencies |
| `api/API.md` | API reference (endpoints, roles, examples) |

## Tech stack
Frontend: HTML, CSS, JavaScript / React | Backend: Python Flask | Database: MySQL / PostgreSQL (SQLite for demo) | Auth: JWT + role-based access control | Payments: Razorpay / Stripe | Version control: Git / GitHub

## Main modules
User registration and authentication, seller management, product catalog, cart and orders, payments, delivery tracking, reviews and ratings, support and disputes, notifications, admin dashboard.

## Run the code snippets
```bash
cd src
pip install -r requirements.txt
python app.py
```
The API starts at `http://localhost:5000/api` (see `api/API.md`).

## Team
| Regd. No. | Name |
|---|---|
| 2025DAMBT11398 | P. Ester Rani |
| 2025DAMBT11399 | P. Juber Ahammad |
| 2025DAMBT11400 | P. Adithya |
| 2025DAMBT11401 | P. Nagalakshmi |
| 2025DAMBT11402 | P. Nataraj Kumar |

_Code snippets and API structure were developed with the help of AI tools (Claude) as encouraged in the assignment._
