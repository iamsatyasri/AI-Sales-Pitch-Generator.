<<<<<<< HEAD
import streamlit as st
import json
import os
import requests
from groq import Groq

# ---------------------------
# Setup Groq API
# ---------------------------
GROQ_API_KEY = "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"
SERP_API_KEY = "3d001104968a1f6b59893bc8567e3c7c187a5e98c4e6e319fae4592c05a7515c"
client = Groq(api_key=GROQ_API_KEY)

# ---------------------------
# Session state initialization
# ---------------------------
if "page" not in st.session_state:
    st.session_state.page = "login"
if "logged_in_user" not in st.session_state:
    st.session_state.logged_in_user = None
if "login_success" not in st.session_state:
    st.session_state.login_success = False

# ---------------------------
# Users JSON file
# ---------------------------
USERS_FILE = "users.json"
if not os.path.exists(USERS_FILE):
    with open(USERS_FILE, "w") as f:
        json.dump({}, f)

# ---------------------------
# Helper functions
# ---------------------------
def load_users():
    with open(USERS_FILE, "r") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}

def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f)

def sign_up(username, password):
    if not username or not password:
        return False, "Please enter username and password."
    users = load_users()
    if username in users:
        return False, "Username already exists."
    users[username] = password
    save_users(users)
    return True, "Sign-up successful!"

def check_login(username, password):
    users = load_users()
    if username in users and users[username] == password:
        return True, "Login successful!"
    return False, "Invalid username or password."

# ---------------------------
# Signup Page
# ---------------------------
def signup_page():
    st.title("📝 Sign Up for AI Sales Pitch Generator")
    username = st.text_input("Username", key="signup_user")
    password = st.text_input("Password", type="password", key="signup_pass")

    if st.button("Sign Up"):
        success, msg = sign_up(username, password)
        if success:
            st.success(msg)
            st.session_state.page = "login"
            st.rerun()
        else:
            st.error(msg)

    if st.button("Already have an account? Login"):
        st.session_state.page = "login"
        st.rerun()

# ---------------------------
# Login Page
# ---------------------------
def login_page():
    st.title("🔐 Login - AI Sales Pitch Generator")
    username = st.text_input("Username", key="login_user")
    password = st.text_input("Password", type="password", key="login_pass")

    if st.button("Login"):
        if not username or not password:
            st.error("Please enter username and password.")
        else:
            success, msg = check_login(username, password)
            if success:
                st.session_state.logged_in_user = username
                st.session_state.login_success = True
                st.success(msg)
                st.session_state.page = "pitch"
                st.rerun()
            else:
                st.error(msg)

    if st.button("Sign Up for new account"):
        st.session_state.page = "signup"
        st.rerun()

# ---------------------------
# Pitch Page
# ---------------------------
def pitch_page(user):
    st.title(f"🚀 Welcome {user}! AI Product Sales Pitch Generator")
    st.markdown("Enter a product name and get a **short, fun, unique sales pitch**!")

    # Custom CSS for product cards
    st.markdown("""
    <style>
    .product-card {background-color: #f5f5f5; padding: 15px; border-radius: 12px; box-shadow: 2px 2px 10px rgba(0,0,0,0.1);}
    .button-link {text-decoration:none; color:white; background-color:#FF5722; padding:8px 16px; border-radius:8px;}
    </style>
    """, unsafe_allow_html=True)

    product_name = st.text_input("Product Name", placeholder="e.g., Apple iPhone 14")

    if st.button("Generate Pitch"):
        if not product_name:
            st.warning("Please enter a product name.")
        else:
            try:
                # Fetch product details
                serp_url = f"https://serpapi.com/search.json?q={product_name}&engine=google_shopping&api_key={SERP_API_KEY}"
                response = requests.get(serp_url, timeout=10)
                data = response.json()

                shopping_results = data.get("shopping_results", [])
                product_info = None
                for item in shopping_results:
                    if item.get("title") and (item.get("link") or item.get("product_link")):
                        product_info = item
                        break

                if not product_info:
                    st.error("❌ No valid product found. Please check the name and try again.")
                else:
                    title = product_info.get("title", "Unknown Product")
                    price = product_info.get("price", "Price Not Available")
                    source = product_info.get("source", "Unknown Seller")
                    link = product_info.get("link") or product_info.get("product_link") or ""
                    image = product_info.get("thumbnail", "")

                    # Generate AI pitch
                    try:
                        prompt = f"""
                        Create a short, catchy, and unique sales pitch in 2-3 sentences.
                        Make it fun, persuasive, and engaging.
                        Product: {title}
                        Price: {price}
                        Seller: {source}
                        Link: {link}
                        If some information is missing, still make it interesting.
                        """
                        chat_completion = client.chat.completions.create(
                            model="llama-3.1-8b-instant",
                            messages=[{"role": "user", "content": prompt}],
                            temperature=0.9
                        )
                        pitch = chat_completion.choices[0].message.content
                    except Exception:
                        pitch = "AI pitch could not be generated at the moment. Please try again later."

                    # Display product card
                    with st.container():
                        st.markdown('<div class="product-card">', unsafe_allow_html=True)
                        col1, col2 = st.columns([1, 2])
                        with col1:
                            if image:
                                st.image(image, width=180)
                            else:
                                st.image("https://via.placeholder.com/180", width=180)
                        with col2:
                            st.subheader(f"✨ {title}")
                            st.markdown(f"**💰 Price:** {price}")
                            st.markdown(f"**🏷 Seller:** {source}")
                            if link:
                                st.markdown(f'<a href="{link}" target="_blank" class="button-link">View Product 🔗</a>', unsafe_allow_html=True)
                            else:
                                st.write("No product link available.")
                        st.markdown('</div>', unsafe_allow_html=True)

                    st.markdown("---")
                    st.subheader("🎯 AI Generated Sales Pitch")
                    st.success(pitch)

            except requests.exceptions.RequestException:
                st.error("Failed to fetch product details. Check your internet or try again later.")
            except Exception as e:
                st.error(f"An unexpected error occurred: {e}")

# ---------------------------
# Page Routing
# ---------------------------
if st.session_state.page == "signup":
    signup_page()
elif st.session_state.page == "login":
    login_page()
elif st.session_state.page == "pitch":
    if st.session_state.logged_in_user:
        pitch_page(st.session_state.logged_in_user)
    else:
        st.session_state.page = "login"
=======
import streamlit as st
import json
import os
import requests
from groq import Groq

# ---------------------------
# Setup Groq API
# ---------------------------
GROQ_API_KEY = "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"
SERP_API_KEY = "3d001104968a1f6b59893bc8567e3c7c187a5e98c4e6e319fae4592c05a7515c"
client = Groq(api_key=GROQ_API_KEY)

# ---------------------------
# Session state initialization
# ---------------------------
if "page" not in st.session_state:
    st.session_state.page = "login"
if "logged_in_user" not in st.session_state:
    st.session_state.logged_in_user = None
if "login_success" not in st.session_state:
    st.session_state.login_success = False

# ---------------------------
# Users JSON file
# ---------------------------
USERS_FILE = "users.json"
if not os.path.exists(USERS_FILE):
    with open(USERS_FILE, "w") as f:
        json.dump({}, f)

# ---------------------------
# Helper functions
# ---------------------------
def load_users():
    with open(USERS_FILE, "r") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}

def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f)

def sign_up(username, password):
    if not username or not password:
        return False, "Please enter username and password."
    users = load_users()
    if username in users:
        return False, "Username already exists."
    users[username] = password
    save_users(users)
    return True, "Sign-up successful!"

def check_login(username, password):
    users = load_users()
    if username in users and users[username] == password:
        return True, "Login successful!"
    return False, "Invalid username or password."

# ---------------------------
# Signup Page
# ---------------------------
def signup_page():
    st.title("📝 Sign Up for AI Sales Pitch Generator")
    username = st.text_input("Username", key="signup_user")
    password = st.text_input("Password", type="password", key="signup_pass")

    if st.button("Sign Up"):
        success, msg = sign_up(username, password)
        if success:
            st.success(msg)
            st.session_state.page = "login"
            st.rerun()
        else:
            st.error(msg)

    if st.button("Already have an account? Login"):
        st.session_state.page = "login"
        st.rerun()

# ---------------------------
# Login Page
# ---------------------------
def login_page():
    st.title("🔐 Login - AI Sales Pitch Generator")
    username = st.text_input("Username", key="login_user")
    password = st.text_input("Password", type="password", key="login_pass")

    if st.button("Login"):
        if not username or not password:
            st.error("Please enter username and password.")
        else:
            success, msg = check_login(username, password)
            if success:
                st.session_state.logged_in_user = username
                st.session_state.login_success = True
                st.success(msg)
                st.session_state.page = "pitch"
                st.rerun()
            else:
                st.error(msg)

    if st.button("Sign Up for new account"):
        st.session_state.page = "signup"
        st.rerun()

# ---------------------------
# Pitch Page
# ---------------------------
def pitch_page(user):
    st.title(f"🚀 Welcome {user}! AI Product Sales Pitch Generator")
    st.markdown("Enter a product name and get a **short, fun, unique sales pitch**!")

    # Custom CSS for product cards
    st.markdown("""
    <style>
    .product-card {background-color: #f5f5f5; padding: 15px; border-radius: 12px; box-shadow: 2px 2px 10px rgba(0,0,0,0.1);}
    .button-link {text-decoration:none; color:white; background-color:#FF5722; padding:8px 16px; border-radius:8px;}
    </style>
    """, unsafe_allow_html=True)

    product_name = st.text_input("Product Name", placeholder="e.g., Apple iPhone 14")

    if st.button("Generate Pitch"):
        if not product_name:
            st.warning("Please enter a product name.")
        else:
            try:
                # Fetch product details
                serp_url = f"https://serpapi.com/search.json?q={product_name}&engine=google_shopping&api_key={SERP_API_KEY}"
                response = requests.get(serp_url, timeout=10)
                data = response.json()

                shopping_results = data.get("shopping_results", [])
                product_info = None
                for item in shopping_results:
                    if item.get("title") and (item.get("link") or item.get("product_link")):
                        product_info = item
                        break

                if not product_info:
                    st.error("❌ No valid product found. Please check the name and try again.")
                else:
                    title = product_info.get("title", "Unknown Product")
                    price = product_info.get("price", "Price Not Available")
                    source = product_info.get("source", "Unknown Seller")
                    link = product_info.get("link") or product_info.get("product_link") or ""
                    image = product_info.get("thumbnail", "")

                    # Generate AI pitch
                    try:
                        prompt = f"""
                        Create a short, catchy, and unique sales pitch in 2-3 sentences.
                        Make it fun, persuasive, and engaging.
                        Product: {title}
                        Price: {price}
                        Seller: {source}
                        Link: {link}
                        If some information is missing, still make it interesting.
                        """
                        chat_completion = client.chat.completions.create(
                            model="llama-3.1-8b-instant",
                            messages=[{"role": "user", "content": prompt}],
                            temperature=0.9
                        )
                        pitch = chat_completion.choices[0].message.content
                    except Exception:
                        pitch = "AI pitch could not be generated at the moment. Please try again later."

                    # Display product card
                    with st.container():
                        st.markdown('<div class="product-card">', unsafe_allow_html=True)
                        col1, col2 = st.columns([1, 2])
                        with col1:
                            if image:
                                st.image(image, width=180)
                            else:
                                st.image("https://via.placeholder.com/180", width=180)
                        with col2:
                            st.subheader(f"✨ {title}")
                            st.markdown(f"**💰 Price:** {price}")
                            st.markdown(f"**🏷 Seller:** {source}")
                            if link:
                                st.markdown(f'<a href="{link}" target="_blank" class="button-link">View Product 🔗</a>', unsafe_allow_html=True)
                            else:
                                st.write("No product link available.")
                        st.markdown('</div>', unsafe_allow_html=True)

                    st.markdown("---")
                    st.subheader("🎯 AI Generated Sales Pitch")
                    st.success(pitch)

            except requests.exceptions.RequestException:
                st.error("Failed to fetch product details. Check your internet or try again later.")
            except Exception as e:
                st.error(f"An unexpected error occurred: {e}")

# ---------------------------
# Page Routing
# ---------------------------
if st.session_state.page == "signup":
    signup_page()
elif st.session_state.page == "login":
    login_page()
elif st.session_state.page == "pitch":
    if st.session_state.logged_in_user:
        pitch_page(st.session_state.logged_in_user)
    else:
        st.session_state.page = "login"
>>>>>>> 6423bb8b210999c2e07575098f4086e788c49167
        st.rerun()