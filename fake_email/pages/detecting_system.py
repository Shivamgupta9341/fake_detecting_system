"""
Fake Email Detection System
Built with Streamlit + Scikit-learn (TF-IDF + Multinomial Naive Bayes)
"""

import re
import pandas as pd
import streamlit as st
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB


if not st.session_state.get("name"):
    st.warning("Please Login First")
    st.switch_page("pages/login.py")

name = st.session_state["name"]
safe_name = html.escape(name)

# ---------------------------------------------------------
# 1. SAMPLE DATASET (25 Fake/Spam + 25 Safe/Real Emails)
# ---------------------------------------------------------
SPAM_EMAILS = [
    "Congratulations! You've won a $1,000 gift card. Click here to claim your prize now!",
    "FREE offer! Get rich quick with our amazing investment opportunity. Act now!",
    "Your account has been compromised. Click this link immediately to verify your password.",
    "You have been selected for a special lottery. Send your bank details to claim $500,000.",
    "URGENT: Your PayPal account will be suspended. Login now at paypal-secure-verify.com",
    "Win an iPhone 15 for FREE! Limited time offer. Click the link below to participate.",
    "Hot singles in your area want to meet you! Click here for free access tonight.",
    "Earn $5000 per week working from home. No experience needed. Sign up today!",
    "Your credit score has been updated. Verify your social security number here.",
    "Congratulations winner! You are today's lucky visitor. Claim your reward now.",
    "ALERT: Unusual login detected on your account. Verify now at secure-login-alert.net",
    "Double your Bitcoin investment in 24 hours. 100% guaranteed returns!",
    "You owe taxes. Pay immediately to avoid arrest. Call this number now.",
    "Buy cheap medications online. No prescription needed. Best price guaranteed!",
    "Your computer has a virus! Download our free antivirus software immediately.",
    "Special discount! Buy now and get 90% off. Limited stock available today only!",
    "Claim your inheritance money from a deceased relative. Reply with personal info.",
    "You've been pre-approved for a $50,000 loan. No credit check required!",
    "Make money online fast. Thousands already earning from home. Join free now!",
    "WARNING: Your email will expire in 24 hours. Update your account information.",
    "Free vacation package! You've been selected. Click to claim your trip to Bahamas.",
    "Invest in our crypto platform and earn passive income of $300 daily guaranteed.",
    "Your Amazon account is locked. Click here to unlock and verify your identity.",
    "Nigerian prince needs your help. Share your bank details for a reward.",
    "Lose 30 pounds in 30 days with this one weird trick doctors don't want you to know.",
]

SAFE_EMAILS = [
    "Hi John, can we reschedule tomorrow's meeting to 3 PM? Let me know if that works.",
    "Please find attached the quarterly report for your review. Let me know your feedback.",
    "Reminder: Your dentist appointment is scheduled for Monday at 10 AM.",
    "Thank you for your order! Your package will arrive within 3-5 business days.",
    "The project deadline has been moved to next Friday. Please update your tasks accordingly.",
    "Happy birthday! Hope you have a wonderful day filled with joy and celebration.",
    "Your subscription has been renewed successfully. Thank you for staying with us.",
    "Team lunch is planned for Thursday at noon. We'll be going to the Italian place.",
    "Please review the attached document and provide your comments by end of week.",
    "Your flight booking is confirmed. Departure: 9:00 AM. Check-in opens 24 hours before.",
    "The library book you reserved is now available for pickup. It will be held for 5 days.",
    "Monthly newsletter: Tips for better productivity and time management at work.",
    "Meeting notes from yesterday's call are attached. Action items are highlighted in yellow.",
    "Your tax return has been processed. Expected refund arrival: 7-10 business days.",
    "Congratulations on completing the Python course! Your certificate is attached.",
    "The invoice for last month's services is attached. Payment is due within 30 days.",
    "We're hosting a webinar next Tuesday at 2 PM on data science trends. Register here.",
    "Your password was changed successfully. If you didn't do this, contact support.",
    "Campus library will be closed on public holidays. Regular hours resume after.",
    "New study materials have been uploaded to the course portal. Check them out.",
    "Your application has been received. We'll be in touch within 5 business days.",
    "Friendly reminder to submit your timesheet before 5 PM on Friday.",
    "The bus schedule has changed. New timings are effective from next Monday.",
    "Your software update is ready to install. Restart your computer at your convenience.",
    "Welcome to the team! Your onboarding documents are ready for you to review.",
]

SUSPICIOUS_WORDS = [
    "free", "winner", "won", "prize", "claim", "urgent", "alert",
    "click", "verify", "password", "account", "suspended", "bank",
    "lottery", "million", "guarantee", "offer", "limited", "act now",
    "earn", "income", "investment", "bitcoin", "crypto", "rich",
    "selected", "congratulations", "reward", "exclusive", "discount",
    "cheap", "buy now", "make money", "work from home", "no experience",
    "inheritance", "prince", "loan", "approved", "compromised",
]

LINK_PATTERN = r"(https?://[^\s]+|www\.[^\s]+|[a-zA-Z0-9\-]+\.[a-zA-Z]{2,}(?:/[^\s]*)?)"


def build_dataset() -> pd.DataFrame:
    """Combine spam (1) and safe (0) sample emails into one shuffled DataFrame."""
    rows = [(text, 1) for text in SPAM_EMAILS] + [(text, 0) for text in SAFE_EMAILS]
    df = pd.DataFrame(rows, columns=["email", "label"])
    return df.sample(frac=1, random_state=42).reset_index(drop=True)


# ---------------------------------------------------------
# 2. TEXT CLEANING
# ---------------------------------------------------------
def clean_text(text: str) -> str:
    """Lowercase email text and keep only meaningful alphabetic words."""
    text = re.sub(r"[^a-z\s]", " ", text.lower())
    words = [word for word in text.split() if len(word) > 1]
    return " ".join(words)


# ---------------------------------------------------------
# 3. MODEL TRAINING (Cached so it runs only once)
# ---------------------------------------------------------
@st.cache_resource(show_spinner=False)
def train_model():
    """Train TF-IDF + Naive Bayes classifier and return model with test accuracy."""
    df = build_dataset()
    df["clean_email"] = df["email"].apply(clean_text)

    X_train, X_test, y_train, y_test = train_test_split(
        df["clean_email"], df["label"], test_size=0.2, random_state=42
    )

    vectorizer = TfidfVectorizer(stop_words="english", max_features=500)
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)

    model = MultinomialNB()
    model.fit(X_train_vec, y_train)

    predictions = model.predict(X_test_vec)
    accuracy = round(accuracy_score(y_test, predictions) * 100, 1)
    return vectorizer, model, accuracy


# ---------------------------------------------------------
# 4. EMAIL ANALYSIS HELPERS
# ---------------------------------------------------------
def find_suspicious_words(text: str) -> list[str]:
    """Return suspicious scam/phishing keywords present in the email."""
    lower_text = text.lower()
    return [word for word in SUSPICIOUS_WORDS if word in lower_text]


def extract_links(text: str) -> list[str]:
    """Extract unique URLs or domain links found in the email."""
    matches = re.findall(LINK_PATTERN, text)
    return list(dict.fromkeys(matches))


def analyze_email(email_text: str, vectorizer: TfidfVectorizer, model: MultinomialNB) -> dict:
    """Run ML prediction, suspicious keyword scan, and link extraction."""
    cleaned = clean_text(email_text)
    vectorized = vectorizer.transform([cleaned])

    prediction = int(model.predict(vectorized)[0])
    probabilities = model.predict_proba(vectorized)[0]

    return {
        "is_spam": prediction == 1,
        "spam_pct": round(float(probabilities[1]) * 100, 1),
        "safe_pct": round(float(probabilities[0]) * 100, 1),
        "suspicious_words": find_suspicious_words(email_text),
        "links": extract_links(email_text),
    }


# ---------------------------------------------------------
# 5. STREAMLIT UI
# ---------------------------------------------------------
def render_results(result: dict) -> None:
    """Display the prediction verdict, probabilities, keywords, and links."""
    if result["is_spam"]:
        st.error(
            f"**SPAM / FAKE EMAIL DETECTED** — {result['spam_pct']}% Spam Probability",
            icon=":material/gpp_bad:",
        )
    else:
        st.success(
            f"**EMAIL LOOKS SAFE** — {result['safe_pct']}% Safe Probability",
            icon=":material/verified_user:",
        )

    # Probability breakdown
    with st.container(border=True):
        st.subheader("Spam vs Safe Probability", anchor=False)
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Spam Probability", f"{result['spam_pct']}%")
            st.progress(result["spam_pct"] / 100)
        with col2:
            st.metric("Safe Probability", f"{result['safe_pct']}%")
            st.progress(result["safe_pct"] / 100)

    # Suspicious keywords
    with st.container(border=True):
        st.subheader("Suspicious Words Found", anchor=False)
        if result["suspicious_words"]:
            badges = " ".join(f":red-badge[{word}]" for word in result["suspicious_words"])
            st.markdown(badges)
        else:
            st.caption("No suspicious words detected.")

    # Extracted links
    with st.container(border=True):
        st.subheader("Links Detected in Email", anchor=False)
        if result["links"]:
            st.markdown("\n".join(f"- `{link}`" for link in result["links"]))
            st.caption("Warning: Do not click unknown URLs.")
        else:
            st.caption("No external links found.")


def main() -> None:
    st.set_page_config(
        page_title="Fake Email Detector",
        page_icon=":material/shield:",
        layout="centered",
    )

    vectorizer, model, accuracy = train_model()

    st.title("Fake Email Detector", anchor=False)
    st.caption("Paste any email below to check whether it is Fake/Spam or Safe.")
    st.badge(f"Test set accuracy: {accuracy}%", icon=":material/analytics:", color="blue")

    email_input = st.text_area(
        "Email Content",
        height=200,
        placeholder="Paste the full email text here...",
    )

    if st.button("Analyze Email", type="primary", icon=":material/search:"):
        if not email_input.strip():
            st.warning("Please paste some email text before analyzing.", icon=":material/warning:")
        else:
            result = analyze_email(email_input, vectorizer, model)
            render_results(result)

    with st.expander("How this detector works (4 simple steps)", icon=":material/menu_book:"):
        st.markdown(
            """
            1. **Load Dataset:** Uses 50 labeled sample emails (25 Fake/Spam and 25 Safe).
            2. **Clean Text:** Converts text to lowercase and removes symbols/numbers.
            3. **Train Model:** Turns words into numbers using **TF-IDF** (ignoring common English stopwords) and trains a **Multinomial Naive Bayes** classifier.
            4. **Analyze Email:** Predicts Spam vs Safe probability and scans for suspicious keywords and links.
            """
        )


if __name__ == "__main__":
    main()
