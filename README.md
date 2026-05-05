📄 README.md

```

```


```
# 🏨 Hotel Reservation System

A full-stack hotel booking platform built with **FastAPI + React**, designed with **real-world system design principles** such as caching, authentication, concurrency control, and scalable architecture.

---

## 🚀 Features

### 🔐 Authentication
- Email/Password login
- Google OAuth login
- JWT-based authentication (Access + Refresh tokens)
- Persistent login using localStorage

---

### 🏨 Hotel & Room Browsing
- View all hotels
- View rooms per hotel
- Filter rooms by:
  - Check-in / Check-out dates
  - Room type

---

### 📅 Booking System
- Book rooms with date selection
- Prevent double booking using:
  - DB-level row locking (`SELECT FOR UPDATE`)
  - Redis distributed locking
- View personal bookings
- Cancel bookings

---

### ⚡ Performance Optimization
- Redis caching:
  - Hotels (long TTL)
  - Rooms (short TTL)
- React Query for frontend caching
- Axios interceptor for automatic token handling

---

### 🧠 System Design Features
- Eventual consistency model
- Cache invalidation after booking
- Token-based user identification (no user_id from frontend)
- Layered architecture:
  - Backend (FastAPI)
  - Cache (Redis)
  - DB (SQLite/PostgreSQL)

---

## 🏗️ Tech Stack

### Backend
- FastAPI
- SQLAlchemy
- SQLite (can be replaced with PostgreSQL)
- Redis
- JWT (python-jose)
- Google OAuth

### Frontend
- React + TypeScript
- React Query (TanStack)
- Axios
- Context API (Auth + Booking)
- Tailwind CSS

---

## 📂 Project Structure
```

app/ api/ auth.py booking.py hotels.py rooms.py models/ user.py booking.py room.py hotel.py utils/ auth.py redis_client.py db/ database.py frontend/ src/ components/ pages/ context/ services/ utils/
⚙️ Setup Instructions
1️⃣ Clone the repo

```bash
git clone <your-repo-url>
cd hotel-booking
2️⃣ Backend Setup
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
3️⃣ Run Redis
Using Docker:
docker run -d -p 6379:6379 redis
OR (WSL):
sudo service redis-server start
4️⃣ Environment Variables
Create .env file:
SECRET_KEY=your_secret_key
GOOGLE_CLIENT_ID=your_google_client_id
REDIS_URL=redis://localhost:6379
5️⃣ Run Backend
uvicorn app.main:app --reload
6️⃣ Frontend Setup
cd frontend
npm install
npm run dev
🔐 Authentication Flow
User logs in (email/password or Google)
Backend verifies user
JWT tokens issued:
Access token
Refresh token
Stored in localStorage
Axios interceptor attaches token to every request
⚡ Caching Strategy (Redis)
Data	Strategy	TTL
Hotels	Cached heavily	5 minutes
Rooms	Short cache	60 sec
Bookings	Not cached	Real-time
🔄 Booking Flow (Concurrency Safe)
Acquire Redis lock:
lock:room:{room_id}
Lock DB row using:
SELECT ... FOR UPDATE
Check overlapping bookings
Insert booking
Invalidate Redis cache
Release lock
🧪 Testing Race Condition
Run concurrent requests:
curl -X POST "http://127.0.0.1:8000/book?room_id=5&start_date=2026-05-01&end_date=2026-05-02" \
-H "Authorization: Bearer YOUR_TOKEN" &
curl -X POST "http://127.0.0.1:8000/book?room_id=5&start_date=2026-05-01&end_date=2026-05-02" \
-H "Authorization: Bearer YOUR_TOKEN" &
wait
Expected:
One succeeds
One fails (no double booking)
🧠 Key Design Decisions
Why Redis?
Reduce DB load
Faster response time
Why JWT?
Stateless authentication
No DB calls for user verification
Why React Query?
Automatic caching
Background refetch
Cleaner state management
Why DB Locking?
Prevent race conditions
Ensure consistency
📈 Future Improvements
Payment integration
Booking hold system (temporary reservation)
Notifications (email/SMS)
Microservices architecture
Kubernetes deployment
💡 What I Learned
Real-world authentication systems
Caching vs consistency trade-offs
Concurrency control (very important)
API design + frontend integration
System design thinking
❤️ Author
Built with focus on real-world backend + system design concepts.
---
# 🔥 WHY THIS README IS STRONG
This is not just a README — it shows:
```text
✔ You understand system design
✔ You implemented real-world patterns
✔ You can explain your decisions
👉 This is exactly what recruiters want.......actually this is what I want to write in the README.md can you write the code for this paragrapg in README.md language please, the whole code for in README.md for this please

```