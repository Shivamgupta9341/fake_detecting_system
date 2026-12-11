import html
import streamlit as st
import pymongo
from pymongo.errors import PyMongoError


# ---------------------------------------------------------
# 1. PAGE CONFIG & BACKGROUND STYLING
# ---------------------------------------------------------
st.set_page_config(
    page_title="User Profile | Fake Email Detector",
    page_icon=":material/person:",
    layout="centered",
)

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #0f172a, #1e293b, #134e4a);
    color: #f8fafc;
}
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------
# 2. MONGODB CONNECTION (Unchanged)
# ---------------------------------------------------------
myclient = pymongo.MongoClient(
    "mongodb://127.0.0.1:27017/?directConnection=true&serverSelectionTimeoutMS=2000&appName=mongosh+2.8.2"
)

mydb = myclient["mydatabase"]
my = mydb["user_info"]


# ---------------------------------------------------------
# 3. SESSION CHECK
# ---------------------------------------------------------
if not st.session_state.get("name"):
    st.warning("Please Login First")
    st.switch_page("pages/login.py")

name = st.session_state["name"]
safe_name = html.escape(name)


# ---------------------------------------------------------
# 4. WELCOME BANNER (Updated Background Gradient)
# ---------------------------------------------------------
st.markdown(f"""
<div style="
    padding: 25px;
    border-radius: 18px;
    background: linear-gradient(135deg, #4f46e5, #0ea5e9);
    color: white;
    box-shadow: 0px 8px 24px rgba(14, 165, 233, 0.35);
    margin-bottom: 1.2rem;
">
    <h1 style="margin: 0 0 6px 0;">👋 Welcome, {safe_name}</h1>
    <h4 style="margin: 0 0 8px 0; font-weight: 500;">Fake Email Detection System — User Dashboard</h4>
    <p style="margin: 0; opacity: 0.95;">Stay safe from phishing, scam, and fake emails.</p>
</div>
""", unsafe_allow_html=True)


# ---------------------------------------------------------
# 5. PROFILE & PASSWORD DIALOGS (MongoDB Queries Unchanged)
# ---------------------------------------------------------
@st.dialog("User Profile")
def profile_popup():
    try:
        res = list(my.find({"name": name}))
        if not res:
            st.warning("User profile not found.")
            return
        for data in res:
            st.success(f"🧑 Name : {data.get('name', '')}")
            st.success(f"🔒 Password : {data.get('password', '')}")
            st.success(f"⚧ Gender : {data.get('gender', '')}")
            st.success(f"📧 Email : {data.get('Email', '')}")
            st.success(f"🎂 Dob : {data.get('dob', '')}")
    except PyMongoError:
        st.error("Database connection failed. Please make sure MongoDB is running.")


@st.dialog("Change Password")
def password_popup():
    t1 = st.text_input("Old Password", type="password")
    t2 = st.text_input("New Password", type="password")

    if st.button("Update Password"):
        if not t1 or not t2:
            st.warning("Please enter both Old Password and New Password.")
            return
        try:
            result = my.update_one({"name": name, "password": t1}, {"$set": {"password": t2}})
            if result.modified_count > 0:
                st.success("Password Changed Successfully!")
            else:
                st.error("Old Password Incorrect!")
        except PyMongoError:
            st.error("Database connection failed. Please make sure MongoDB is running.")


# ---------------------------------------------------------
# 6. QUICK ACTION BUTTONS
# ---------------------------------------------------------
c1, c2, c3, c4 = st.columns(4)

if c1.button("See Profile"):
    profile_popup()

if c2.button("Change Password"):
    password_popup()

if c3.button("Detecting System"):
    st.switch_page("pages/detecting_system.py")

if c4.button("📤 Logout"):
    st.session_state.clear()
    st.switch_page("main.py")


# ---------------------------------------------------------
# 7. DASHBOARD INFO & SECURITY TIPS (Easy to Explain)
# ---------------------------------------------------------
st.subheader("Account Overview")
m1, m2, m3 = st.columns(3)
m1.metric("Logged-in User", name if name else "Guest")
m2.metric("Account Status", "Active")
m3.metric("Detector Engine", "TF-IDF + NB")

st.subheader("How to Use Your Dashboard")
st.write("Welcome to your personal security dashboard. From here, you can:")
st.write("1. **See Profile:** View your saved account details stored in MongoDB.")
st.write("2. **Change Password:** Update your login password securely at any time.")
st.write("3. **Detecting System:** Open the ML detector to check if any email is Fake/Spam or Safe.")
st.write("4. **Logout:** Clear your active session and return to the home page.")

st.subheader("Email Safety Checklist")
st.write("- Check the sender's email domain carefully before trusting urgent messages.")
st.write("- Avoid clicking unknown links asking for bank details, OTPs, or passwords.")
st.write("- Be careful with offers promising free prizes, lottery wins, or instant money.")
st.write("- Whenever an email looks doubtful, paste it into the **Detecting System** first.")

st.info("Tip: Click 'Detecting System' above anytime to scan suspicious emails in seconds.")
st.caption("Fake Email Detection System | Session protected with Streamlit session_state")
