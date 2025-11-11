
## ⚙️ Setup Instructions

### 1. Create and activate virtual environment
```bash
python -m venv venv
venv\Scripts\activate  # on Windows

2. Install dependencies
pip install flask flask_sqlalchemy

3. Initialize database
sqlite3 db/hotel.db < sql/schema.sql

4. Run the application
python src/app.py

5. Access in browser
http://127.0.0.1:5000/

👩‍💻 Admin Login

Visit /admin route to access admin dashboard.


*(If you want, I can remove emoji and formatting for a plainer version.)*

---

### 3️⃣ Save the file
- In Notepad, click **File → Save As…**
- Go to the **main folder** (where all your project folders are):