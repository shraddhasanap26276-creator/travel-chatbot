import streamlit as st
import sqlite3
import bcrypt
import random

# ---------------- DATABASE ----------------

conn = sqlite3.connect("travelbuddy.db", check_same_thread=False)
c = conn.cursor()

c.execute("""CREATE TABLE IF NOT EXISTS users(
            username TEXT PRIMARY KEY,
            password TEXT,
            is_admin INTEGER DEFAULT 0)""")

c.execute("""CREATE TABLE IF NOT EXISTS bookings(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            destination TEXT,
            days INTEGER,
            people INTEGER,
            seat TEXT,
            total REAL)""")

conn.commit()

# ---------------- DATA ----------------

DESTINATIONS = {
    "Goa 🏖️": 3000,
    "Manali ❄️": 2500,
    "Jaipur 🏰": 2000,
    "Dubai 🏙️": 13000,
    "Paris 🗼": 14000,
    "Tokyo 🍣": 16000,
    "Bali 🌊": 11000,
    "New York 🍕": 17000
}

FOOD_FUN = {
    "Goa 🏖️": "🍤 Ready for spicy seafood or veg thali? 😄",
    "Manali ❄️": "☕ Maggi in snow or hot chocolate lover?",
    "Jaipur 🏰": "🥘 Dal Baati challenge accepted?",
    "Dubai 🏙️": "🍖 Shawarma craving activated?",
    "Paris 🗼": "🥐 Croissant & coffee mood?",
    "Tokyo 🍣": "🍣 Sushi expert or ramen addict?",
    "Bali 🌊": "🍹 Tropical smoothie fan?",
    "New York 🍕": "🍕 Giant pizza slice ready?"
}

COUPONS = {"TRAVEL10": 0.10, "SUMMER20": 0.20}
CURRENCY = {"USD": 0.012, "EUR": 0.011, "AED": 0.044}
GST = 0.05

# ---------------- HELPER FUNCTIONS ----------------

def hash_password(password):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt())

def check_password(password, hashed):
    return bcrypt.checkpw(password.encode(), hashed)

def calculate_cost(base, days, people, budget):
    multiplier = {"Low":1, "Medium":1.5, "High":2.5}
    subtotal = base * days * people * multiplier[budget]
    total = subtotal + subtotal * GST
    return total

def apply_coupon(total, code):
    if code in COUPONS:
        return total - total * COUPONS[code]
    return total

# ---------------- SESSION ----------------

if "user" not in st.session_state:
    st.session_state.user = None
if "admin" not in st.session_state:
    st.session_state.admin = False

# ---------------- UI ----------------

st.title("🌍 TravelBuddy Pro Ultimate ✨")
st.markdown("Plan. Laugh. Travel. Repeat. 😎✈️")

menu = st.sidebar.selectbox("Menu", ["Login", "Signup", "Dashboard", "History", "Admin"])

# ---------------- SIGNUP ----------------

if menu == "Signup":
    st.subheader("📝 Create Account")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Signup"):
        hashed = hash_password(password)
        try:
            c.execute("INSERT INTO users(username,password) VALUES (?,?)",
                      (username, hashed))
            conn.commit()
            st.success("Account created! Please login.")
        except:
            st.error("Username already exists!")

# ---------------- LOGIN ----------------

elif menu == "Login":
    st.subheader("🔐 Login")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        c.execute("SELECT * FROM users WHERE username=?",(username,))
        user = c.fetchone()

        if user and check_password(password, user[1]):
            st.session_state.user = username
            st.session_state.admin = user[2] == 1
            st.success("Login Successful 🎉")
        else:
            st.error("Invalid credentials")

# ---------------- DASHBOARD ----------------

elif menu == "Dashboard":

    if not st.session_state.user:
        st.warning("Please login first!")
    else:
        st.subheader("✈️ Book Your Dream Trip")

        destination = st.selectbox("Select Destination", list(DESTINATIONS.keys()))

        st.markdown("🤣 Funny Question Time!")
        st.radio("If suitcase gets lost what hurts most?",
                 ["Clothes 👗", "Charger 🔌", "Snacks 🍫", "I am chill 😎"])

        st.markdown("🍴 Food Fun:")
        st.info(FOOD_FUN[destination])

        days = st.number_input("Days", 1, 30)
        people = st.number_input("People", 1, 10)
        budget = st.selectbox("Budget Type", ["Low", "Medium", "High"])
        seat = st.selectbox("Seat Preference", ["Window ✨", "Aisle 🚶", "Middle 😅"])
        coupon = st.text_input("Coupon Code (optional)")

        if st.button("Calculate & Book"):
            base = DESTINATIONS[destination]
            total = calculate_cost(base, days, people, budget)
            total = apply_coupon(total, coupon)

            st.success(f"Total Payable: ₹ {int(total)} 💳")

            currency = st.selectbox("Convert Currency", ["None","USD","EUR","AED"])
            if currency != "None":
                converted = total * CURRENCY[currency]
                st.info(f"Converted: {round(converted,2)} {currency}")

            c.execute("INSERT INTO bookings(username,destination,days,people,seat,total) VALUES (?,?,?,?,?,?)",
                      (st.session_state.user,destination,days,people,seat,total))
            conn.commit()

            st.balloons()
            st.success("🎉 Booking Confirmed!")

# ---------------- HISTORY ----------------

elif menu == "History":

    if not st.session_state.user:
        st.warning("Login first!")
    else:
        st.subheader("📜 Your Booking History")
        c.execute("SELECT * FROM bookings WHERE username=?",
                  (st.session_state.user,))
        rows = c.fetchall()

        for row in rows:
            st.write(f"🌍 {row[2]} | 👥 {row[4]} | 📅 {row[3]} days | 💺 {row[5]} | ₹ {int(row[6])}")

# ---------------- ADMIN ----------------

elif menu == "Admin":

    if not st.session_state.admin:
        st.warning("Admin access only!")
    else:
        st.subheader("👑 Admin Dashboard")

        st.markdown("### 👥 Users")
        c.execute("SELECT username FROM users")
        for user in c.fetchall():
            st.write(user[0])

        st.markdown("### 📦 All Bookings")
        c.execute("SELECT * FROM bookings")
        for b in c.fetchall():
            st.write(f"{b[1]} booked {b[2]} | ₹ {int(b[6])}")

        st.success("Admin Panel Loaded Successfully")
