# ServiCon

**An AI-powered platform for booking local services.** Customers find and book electricians, plumbers, cleaners, tutors and repair technicians. Providers manage their work. Admins watch the whole platform through live charts and AI insights.

Built with Django, Bootstrap 5 and Chart.js. AI features use the Groq API.

![ServiCon home page](<img width="627" height="325" alt="home" src="https://github.com/user-attachments/assets/0069d486-77d4-4f1c-9cda-af0ef3657071" />
)

## What it does

**Customers**
- Register and log in, then browse services by category
- Search in plain English, for example `AC repair in Lucknow under 800`
- Book a service with a date, time and address, and follow the booking through every stage
- Cancel a booking while it is pending or accepted
- Rate and review a job once it is completed
- Get service recommendations based on past bookings, city and ratings

**Service providers**
- Create a professional profile and list services with prices
- Accept or reject booking requests, then start and complete the work
- See earnings, ratings, reviews and a monthly booking chart on their own dashboard

**Admins**
- Overview page with summary cards and charts
- Reports with a date range, category and provider tables, and CSV export
- Manage users, verify providers, manage categories, view all bookings and hide reviews

## Booking stages

`Pending` → `Accepted` → `In progress` → `Completed`

A provider can also reject a pending request, and a customer can cancel while a booking is pending or accepted. The server refuses any change that skips these rules, and a completed booking can be reviewed only once.

## AI features

- **Chat assistant** on every page. It answers from the real list of services and links to them.
- **Smart search** that turns a sentence into category, city, price and rating filters.
- **Recommendations** for each customer.
- **Review sentiment** that labels each review as positive, neutral or negative.
- **AI insights** on the admin and provider dashboards, which turn the booking numbers into plain advice.

Each feature has a built-in fallback. If the AI service is down or no key is set, the site keeps working and shows that the built-in version answered.

## Screenshots

### Customer pages

| | |
|---|---|
| ![Home]<img width="627" height="325" alt="home" src="https://github.com/user-attachments/assets/d85b46ba-8631-4e84-9da9-a355c114531a" />
 | ![Categories and services]<img width="627" height="323" alt="categories" src="https://github.com/user-attachments/assets/c4d007a0-2622-424a-a40d-6ec93080e88b" />
|
| ![Service details and reviews]<img width="627" height="327" alt="service-detail" src="https://github.com/user-attachments/assets/874e1526-d4b8-453c-81e5-7a0ee0dd245d" />
| ![Chat assistant]<img width="627" height="329" alt="chatbot" src="https://github.com/user-attachments/assets/8fc77cd6-281f-45ad-9254-dacac81f74a4" />
 |
| ![Login]<img width="627" height="337" alt="login" src="https://github.com/user-attachments/assets/869b8954-d8d6-4e35-93b1-1ed8031e6bb0" />
 | ![Sign up]<img width="627" height="327" alt="signup" src="https://github.com/user-attachments/assets/bbca9d40-4172-482c-b2fc-6a4149d2e689" />
|

### Admin dashboard

![Platform overview]<img width="627" height="324" alt="admin-overview" src="https://github.com/user-attachments/assets/d584b761-2667-4101-b3b1-eb18e102a0dd" />


![Charts: bookings by status, per month and by category]<img width="627" height="332" alt="admin-charts" src="https://github.com/user-attachments/assets/0a3af6bd-2596-411a-a99c-3ad86d6eb0b4" />


![AI insights]<img width="627" height="325" alt="ai-insights" src="https://github.com/user-attachments/assets/fc31aa93-3c5c-4b28-aad1-68621d3ea6eb" />


### Reports

![Reports with date range]<img width="627" height="325" alt="reports" src="https://github.com/user-attachments/assets/90bdea9b-30bc-4575-b580-25db517134e5" />


![Category report, top providers and AI insights]<img width="627" height="331" alt="reports-ai" src="https://github.com/user-attachments/assets/5e380492-aa3e-457b-b364-a4f51575c51c" />


### Admin management

| | |
|---|---|
| ![All bookings]<img width="627" height="324" alt="bookings" src="https://github.com/user-attachments/assets/9d380789-58cb-4ade-9382-a553fea45679" />
 | ![Users]<img width="627" height="324" alt="bookings" src="https://github.com/user-attachments/assets/069f748f-1466-4dd9-a908-8923e6534e30" />
 |
| ![Providers]<img width="627" height="322" alt="providers" src="https://github.com/user-attachments/assets/4ff5debf-8c65-4bc0-b509-a96e7b6f495b" />
| ![Categories]<img width="627" height="323" alt="categories" src="https://github.com/user-attachments/assets/b4eeddc4-dcd7-433d-9cd3-6b4f641c80c8" />
 |
| ![Review moderation]<img width="627" height="330" alt="reviews" src="https://github.com/user-attachments/assets/50a0573f-10a5-4f3d-af15-6628b1ff1e9f" />
| ![Django admin]<img width="627" height="328" alt="django-admin" src="https://github.com/user-attachments/assets/ecd88cdf-e0c5-49e7-8887-f0a5a7d14d50" />
 |

## Tech stack

- **Backend:** Python, Django 5, Django ORM, Django authentication and forms
- **Database:** SQLite
- **Frontend:** HTML, CSS, Bootstrap 5, Bootstrap Icons, JavaScript
- **Charts:** Chart.js
- **AI:** Groq API (the client also supports OpenAI, OpenRouter and Gemini)

## Project structure

- `accounts/` users, roles, login, registration and profile
- `services/` categories, provider profiles, services, search and filters
- `bookings/` booking requests, status changes and tracking
- `reviews/` ratings, comments and sentiment
- `ai/` AI client and features
- `dashboard/` customer, provider and admin dashboards, reports and admin pages
- `templates/` and `static/` the frontend
- `servicon/` project settings and main URLs

## Run it locally

You need Python 3.10 or newer.

```bash
git clone https://github.com/Shreya16sh/ServiCon.git
cd ServiCon
python -m venv venv
```

Activate the virtual environment.

On Windows (Command Prompt):
```bat
venv\Scripts\activate
```

On macOS or Linux:
```bash
source venv/bin/activate
```

Then:

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Open http://127.0.0.1:8000

`seed_demo` loads sample categories, providers, customers, bookings and reviews so the dashboards have data.

## Demo accounts

- **Admin:** `admin` / `Admin@123`
- **Customers:** `rahul`, `priya`, `amit`, `sneha` / `Demo@1234`
- **Providers:** `sunil_electric`, `anita_clean`, `rakesh_plumb`, `meera_tutor`, `imran_ac` / `Demo@1234`

Change these passwords before using the project anywhere public.

## Turn on the AI features

1. Get a key from [Groq](https://console.groq.com/keys).
2. Copy `.env.example` to `.env` and fill it in:

```
AI_PROVIDER=groq
AI_API_KEY=your-api-key-here
AI_MODEL=openai/gpt-oss-120b
```

3. Restart the server.

Never commit your `.env` file. It is listed in `.gitignore`.

Model names change over time. If the AI returns a "model not found" error, check your provider's model list and update `AI_MODEL`.

## Security notes

- Passwords are hashed and every form has CSRF protection
- Each private page checks the user's role
- Providers can change only their own services and bookings, and customers can open only their own bookings
- For real deployment, set `DJANGO_DEBUG=False`, use a strong `DJANGO_SECRET_KEY` and set `ALLOWED_HOSTS`

## Future scope

- Online payments with UPI, cards and wallets
- Map view and booking by time slot
- Email, SMS or WhatsApp alerts
- Photo upload for service problems
- Android and iOS apps
- More cities and categories
