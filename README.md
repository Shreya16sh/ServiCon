# ServiCon – AI-Powered Local Service Booking Platform

Django 5 · Bootstrap 5 · Chart.js · SQLite · Gemini API

## Run
```bash
python -m venv venv && source venv/bin/activate     # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                # optional: add GEMINI_API_KEY
python manage.py migrate                        
python manage.py runserver
```
Open http://127.0.0.1:8000

## Demo accounts
| Role | Username | Password |
|---|---|---|
| Admin | admin | Admin@123 |
| Customers | rahul, priya, amit, sneha | Demo@1234 |
| Providers | sunil_electric, anita_clean, rakesh_plumb, meera_tutor, imran_ac | Demo@1234 |

## Apps
| App | Responsibility |
|---|---|
| accounts | Custom User (customer / provider / admin), register, login, profile, role decorators |
| services | Categories, provider profiles, services CRUD, browse/search/filter |
| bookings | Request, accept/reject, start, complete, cancel, status tracker |
| reviews | 1–5 ratings, comments, sentiment, moderation flag |
| ai | Gemini client + chatbot, smart search, recommendations, sentiment, insights |
| dashboard | Customer / provider / admin dashboards, Chart.js reports, admin management, CSV export |

## Booking lifecycle
`pending → accepted → in_progress → completed` · provider can reject a pending request · customer can cancel while pending/accepted · only completed bookings can be reviewed (once).

## AI features
Set `API_KEY` in `.env` (free key: https://aistudio.google.com/apikey). **Without a key every feature still works** using built-in fallbacks.

| Feature | Where | With Gemini | Fallback |
|---|---|---|---|
| Chatbot | floating button on every page | answers from the live service catalog | rule-based + search |
| Smart search | home hero, Browse page toggle | parses “plumber in Lucknow under 500” | regex/keyword parser |
| Recommendations | customer dashboard, home | personalised reason text | score by history, city, rating |
| Review sentiment | on every new review | classifies + scores | lexicon + star rating |
| Insights | admin dashboard/reports, provider dashboard | narrative analysis | computed bullet points |

The key is read from the environment only and is never sent to the browser.

## Security notes
CSRF on every form/POST, role checks on every private view, providers can only touch their own services/bookings, customers only their own bookings. For production set `DJANGO_DEBUG=False`, a real `DJANGO_SECRET_KEY`, and `ALLOWED_HOSTS`.

## Using MySQL instead of SQLite
`pip install mysqlclient`, then replace `DATABASES` in `servicon/settings.py` with the MySQL engine settings.
