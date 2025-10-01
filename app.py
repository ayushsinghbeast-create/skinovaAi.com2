import streamlit as st
import pandas as pd
from datetime import datetime
import base64
from io import BytesIO
from PIL import Image
import random
import time
import json # Used for handling complex data storage in the mock DB

# --- 1. CONFIGURATION AND INITIAL STATE (MOCK DB) ---

# Set a unique key for the application ID (helpful for hypothetical deployment)
APP_ID = "SkinovaAi_App_V3_Hyper"

# Global color definitions for easy styling
BLUE_SOFT = "#4A90E2"
PASTEL_PINK = "#FDE2E8"
PASTEL_BLUE = "#E2F0FD"
PASTEL_GREEN = "#E2FDE8"
PASTEL_YELLOW = "#FDFDE2" # Added for Pro Pro

# Plan Data (UPDATED as per user request: 399 and 799 pricing)
PLANS = {
    'Free': {
        'price': '₹0/mo',
        'features': ['Limited Skin Analyzer', 'Partial Academy Access', 'View Forum Posts', 'Nurse Consultations (Limited)'],
        'color': PASTEL_BLUE
    },
    'Pro': {
        'price': '₹399/mo',
        'features': ['Full Skin Analyzer & History', 'Full Academy Access', 'Forum Posting & Upvoting', 'Skin Coach Consultations'],
        'color': PASTEL_GREEN
    },
    'Premium': {
        'price': '₹799/mo',
        'features': ['ALL Pro Features', 'Expert Consultation (Dermatologist)', '24/7 Live Chat', 'Future Skin Prediction (Mock AR)'],
        'color': PASTEL_PINK
    },
    'Premium Pro': {
        'price': '₹1199/mo', # Using a higher price for the ultimate tier
        'features': ['ALL Premium Features', 'Custom DNA-Based Routine (Mock)', 'Exclusive Monthly Masterclass Access', 'Priority 1-Day Response Time'],
        'color': PASTEL_YELLOW
    }
}

def init_session_state():
    """Initializes the mock database and application state."""
    if 'initialized' not in st.session_state:
        st.session_state.initialized = True
        
        # UI State
        st.session_state.page = 'login'
        st.session_state.logged_in = False
        st.session_state.current_user_email = None
        st.session_state.dark_mode = False

        # Mock Database Tables
        st.session_state.users = pd.DataFrame(
            columns=['email', 'password', 'name', 'plan', 'referral_code', 'referred_by', 'referral_points', 'academy_progress', 'is_expert']
        )
        # Seed users (password is 'password')
        st.session_state.users.loc[0] = ['admin@skinova.ai', 'password', 'Admin User', 'Premium Pro', 'SKIN_A_100', None, 500, {'Cleansing': True, 'Anti-aging': False, 'Acne-care': True, 'Diet': False, 'Mental Health': False}, True]
        st.session_state.users.loc[1] = ['expert@derm.ai', 'password', 'Dr. Verified', 'Premium Pro', 'DERM_E_200', None, 100, {'Cleansing': True, 'Anti-aging': True, 'Acne-care': True, 'Diet': True, 'Mental Health': True}, True]
        st.session_state.users.loc[2] = ['test@user.ai', 'password', 'Regular User', 'Free', 'USER_R_300', 'SKIN_A_100', 0, {'Cleansing': False, 'Anti-aging': False, 'Acne-care': False, 'Diet': False, 'Mental Health': False}, False]

        st.session_state.analysis_history = pd.DataFrame(
            columns=['user_email', 'date', 'image_b64', 'skin_type', 'acne_level', 'wrinkle_level', 'ai_score', 'report_details', 'mock_article', 'compliance_text']
        )
        
        st.session_state.forum_posts = pd.DataFrame(
            data={
                'id': [1, 2],
                'user_email': ['expert@derm.ai', 'test@user.ai'], # First one is an expert post
                'category': ['Anti-aging', 'Acne-care'],
                'title': ['Expert Review: Retinol vs. Bakuchiol', 'Why does my T-Zone get so oily?'],
                'content': ['Retinol is clinically proven, but for sensitive skin, Bakuchiol provides a plant-based alternative with fewer side effects.', 'I have combination skin, but my T-Zone is always shiny by midday. Any product or routine suggestions?'],
                'upvotes': [25, 8],
                'replies': [
                    [{'user': 'Jane Doe', 'text': 'I switched to Bakuchiol and my redness is gone!'},
                     {'user': 'Alex K.', 'text': 'The Ordinary Ascorbic Acid is a great budget option.'}],
                    [{'user': 'Dr. Expert', 'text': 'This is common! Look for niacinamide in your routine to help regulate oil production.'}]
                ],
                'is_expert': [True, False]
            },
            columns=['id', 'user_email', 'category', 'title', 'content', 'upvotes', 'replies', 'is_expert']
        )
        
        st.session_state.bookings = pd.DataFrame(
            columns=['user_email', 'date_time', 'type', 'expert_name']
        )

        st.session_state.quiz_scores = pd.DataFrame(
            columns=['user_email', 'quiz_category', 'score', 'date']
        )
        
        st.session_state.certifications = {} # Stores {'email': ['Cleansing', 'Acne-care']}

# --- 2. DATA / MOCK CONTENT (Enhanced) ---

PRODUCT_RECOMMENDATIONS = {
    'Oily': ['Oil Control Cleanser', 'Salicylic Acid Toner', 'Lightweight Gel Moisturizer'],
    'Dry': ['Cream Cleanser', 'Hyaluronic Acid Serum', 'Rich Barrier Cream'],
    'Normal': ['Gentle Foaming Cleanser', 'Hydrating Mist', 'SPF 30 Daily Lotion'],
    'Combination': ['Gentle Foaming Cleanser', 'Niacinamide Serum (T-Zone)', 'Hydrating Lotion (Cheeks)']
}

# Added multi-question quizzes and a masterclass flag
ACADEMY_CONTENT = {
    'Cleansing': {
        'type': 'video', 'link': 'https://www.youtube.com/embed/H009oYV9-T8', 
        'article': "## The Art of the Double Cleanse\nDouble cleansing is a method originating from Korea that involves using two types of cleansers: an oil-based cleanser followed by a water-based cleanser.\n\n### Step 1: Oil-Based Cleanser\nThis dissolves oil-based impurities like sebum, sunscreen, and makeup. The oil cleanser should be applied to dry skin.\n\n### Step 2: Water-Based Cleanser\nThis removes water-based residue like sweat and dirt, ensuring your skin is perfectly prepped for treatment.",
        'quizzes': {
            'q1': {'text': 'What is the primary purpose of the first step (oil-based) in a double cleanse?', 'options': ['Exfoliate dead skin', 'Remove water-based impurities', 'Dissolve sunscreen and makeup', 'Hydrate the skin'], 'answer': 'Dissolve sunscreen and makeup'},
            'q2': {'text': 'Should the oil cleanser be applied to wet or dry skin?', 'options': ['Wet', 'Dry'], 'answer': 'Dry'},
        }
    },
    'Anti-aging': {
        'type': 'article', 'link': 'https://www.youtube.com/embed/j4F2o1rX_2o',
        'article': "## Retinol: The Gold Standard\nRetinol (Vitamin A derivative) is proven to boost collagen production, increase cell turnover, and reduce the appearance of fine lines and wrinkles. Start slow (1-2 times a week) to build tolerance and always use SPF during the day. Retinoids work best when applied in the evening.",
        'quizzes': {
            'q1': {'text': 'Which ingredient is considered the gold standard for anti-aging?', 'options': ['Niacinamide', 'Vitamin E', 'Retinol', 'Ceramides'], 'answer': 'Retinol'},
            'q2': {'text': 'When should Retinol generally be applied?', 'options': ['Morning', 'Evening'], 'answer': 'Evening'},
        }
    },
    'Acne-care': {
        'type': 'video', 'link': 'https://www.youtube.com/embed/4yW4t9i1r1k', 
        'article': "## Benzoyl Peroxide vs. Salicylic Acid\n- **Benzoyl Peroxide:** Kills acne-causing bacteria and reduces inflammation.\n- **Salicylic Acid (BHA):** Exfoliates inside the pore lining, breaking down blackheads and whiteheads. BHA is oil-soluble, allowing it to penetrate pores deeply.",
        'quizzes': {
            'q1': {'text': 'Which acid primarily targets the inside of the pore lining?', 'options': ['Glycolic Acid', 'Lactic Acid', 'Salicylic Acid', 'Azelaic Acid'], 'answer': 'Salicylic Acid'},
            'q2': {'text': 'What is the main function of Benzoyl Peroxide?', 'options': ['Hydration', 'Killing P. Acnes Bacteria', 'Sun Protection'], 'answer': 'Killing P. Acnes Bacteria'},
        }
    },
    'Masterclass: Peptides & Barrier Repair': {
        'is_pro_masterclass': True,
        'type': 'article', 'link': 'https://www.youtube.com/embed/c1f5b4QcI4M',
        'article': "## Pro Exclusive: Advanced Barrier Repair\nPeptides are chains of amino acids that serve as the building blocks of proteins like collagen and elastin. They act as messengers, telling your skin cells to produce more collagen. Copper peptides, in particular, are powerful for wound healing and firming.",
        'quizzes': {
            'q1': {'text': 'What are peptides chains of?', 'options': ['Fats', 'Amino Acids', 'Sugars'], 'answer': 'Amino Acids'},
        }
    },
    'Diet': {
        'type': 'article', 'link': 'https://www.youtube.com/embed/c1f5b4QcI4M',
        'article': "## The Gut-Skin Axis\nInflammation in the gut often manifests on the skin. Consuming probiotics (fermented foods) and prebiotics (fiber) can significantly improve skin clarity and hydration. A healthy gut equals calm skin.",
        'quizzes': {
            'q1': {'text': 'What is the key relationship between the gut and skin health called?', 'options': ['The Microbiome Loop', 'The Gut-Skin Axis', 'The Digestive Feedback', 'The Immune Pathway'], 'answer': 'The Gut-Skin Axis'},
        }
    },
    'Mental Health': {
        'type': 'video', 'link': 'https://www.youtube.com/embed/O-6f5wQXUhk',
        'article': "## Stress Management for Better Skin\nCortisol (the stress hormone) can trigger oil production and inflammation, worsening acne and eczema. Simple meditation and deep breathing exercises can lower cortisol levels. High cortisol can also weaken the skin barrier.",
        'quizzes': {
            'q1': {'text': 'Which hormone, released during stress, can worsen skin conditions?', 'options': ['Estrogen', 'Insulin', 'Dopamine', 'Cortisol'], 'answer': 'Cortisol'},
        }
    }
}

# --- 3. HELPER FUNCTIONS ---

def get_current_user_data():
    """Retrieves the current user's data row from the DataFrame."""
    if st.session_state.current_user_email:
        user_df = st.session_state.users[st.session_state.users['email'] == st.session_state.current_user_email]
        if not user_df.empty:
            return user_df.iloc[0].to_dict()
    return None

def is_pro(user_data):
    """Checks if the user has Pro, Premium, or Premium Pro plan."""
    return user_data is not None and user_data['plan'] in ['Pro', 'Premium', 'Premium Pro']

def is_premium_pro(user_data):
    """Checks if the user has Premium Pro plan."""
    return user_data is not None and user_data['plan'] == 'Premium Pro'

def update_user_data(field, value):
    """Updates a single field for the current user in the mock DB."""
    if st.session_state.current_user_email:
        idx = st.session_state.users[st.session_state.users['email'] == st.session_state.current_user_email].index[0]
        st.session_state.users.loc[idx, field] = value

def set_page(page_name):
    """Router function, called by sidebar buttons."""
    st.session_state.page = page_name
    st.rerun()

# --- 4. UI/CSS STYLING (Unchanged to maintain existing aesthetic) ---

def set_app_styles():
    """Applies global and conditional CSS styles for UI aesthetics."""
    
    # Dynamic Colors based on Dark Mode
    if st.session_state.get('dark_mode', False):
        BG_COLOR = "#0F172A" # Slate 900
        TEXT_COLOR = "#F1F5F9" # Slate 100
        CARD_BG = "#1E293B" # Slate 800
        PRIMARY = BLUE_SOFT
    else:
        BG_COLOR = "#FFFFFF" # White
        TEXT_COLOR = "#1F2937" # Dark Grey
        CARD_BG = "#F9FAFB" # Light Grey
        PRIMARY = BLUE_SOFT

    css = f"""
    <style>
        /* Global Background and Text */
        .stApp {{
            background-color: {BG_COLOR};
            color: {TEXT_COLOR};
            font-family: 'Inter', sans-serif;
            transition: all 0.3s;
        }}
        
        /* Main Sidebar Customization */
        [data-testid="stSidebar"] {{
            background-color: {CARD_BG};
            border-right: 1px solid {PRIMARY}1A;
            transition: all 0.3s;
        }}
        
        /* Header and Title Style */
        h1, h2, h3, h4 {{
            color: {PRIMARY};
            font-weight: 700;
        }}
        
        /* Card Styling for Dashboard & Analyzer */
        .stCard, .stAlert, .card-custom {{
            background-color: {CARD_BG};
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 15px;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -2px rgba(0, 0, 0, 0.06);
            border: 1px solid {PRIMARY}20;
            transition: all 0.3s;
        }}
        .card-custom:hover {{
            box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -4px rgba(0, 0, 0, 0.1);
            transform: translateY(-2px);
        }}

        /* FIX: Styling native buttons to look like sidebar links */
        /* Target all buttons within the sidebar */
        [data-testid="stSidebar"] .stButton > button {{
            background-color: transparent !important;
            color: {TEXT_COLOR} !important;
            border: none !important;
            text-align: left;
            width: 100%;
            padding: 10px 15px;
            margin: 0;
            font-size: 1em;
            line-height: 1.5;
            transition: all 0.2s;
            box-shadow: none !important;
        }}
        
        /* Highlight selected button using the 'primary' type styling */
        /* This targets the selected button (which is set as 'primary' type in Python) */
        [data-testid="stSidebar"] button[kind="primary"] {{
            background-color: {PRIMARY}20 !important;
            color: {BLUE_SOFT} !important;
            font-weight: 600 !important;
        }}
        
        /* Reverting the primary color button in the sidebar back to link color */
        /* Prevents the 'Log Out' button from being blue if it's primary */
        [data-testid="stSidebar"] .stButton:last-child > button {{
             background-color: {PRIMARY} !important;
             color: white !important;
        }}
        
        /* Hover effect for sidebar buttons */
        [data-testid="stSidebar"] .stButton > button:hover {{
            background-color: {PRIMARY}10 !important;
        }}
        
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)
    
# --- 5. AUTHENTICATION (Unchanged) ---

def auth_page():
    st.title("SkinovaAi - Welcome")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("Login")
        with st.form("login_form"):
            login_email = st.text_input("Email", key='login_email')
            login_password = st.text_input("Password", type="password", key='login_password')
            login_button = st.form_submit_button("Log In")

            if login_button:
                user_match = st.session_state.users[
                    (st.session_state.users['email'] == login_email) & 
                    (st.session_state.users['password'] == login_password)
                ]
                if not user_match.empty:
                    st.session_state.logged_in = True
                    st.session_state.current_user_email = login_email
                    st.session_state.page = 'dashboard'
                    st.rerun()
                else:
                    st.error("Invalid email or password.")
    
    with col2:
        st.subheader("Signup")
        with st.form("signup_form"):
            signup_name = st.text_input("Full Name", key='signup_name')
            signup_email = st.text_input("Email", key='signup_email_input')
            signup_password = st.text_input("Password", type="password", key='signup_password_input')
            referral_code_input = st.text_input("Referral Code (Optional)", key='referral_code_input')
            signup_button = st.form_submit_button("Sign Up")

            if signup_button:
                if st.session_state.users['email'].str.contains(signup_email).any():
                    st.error("User with this email already exists.")
                elif not signup_email or not signup_password or not signup_name:
                    st.error("Please fill in all required fields.")
                else:
                    new_user_data = {
                        'email': signup_email,
                        'password': signup_password,
                        'name': signup_name,
                        'plan': 'Free',
                        'referral_code': f"SKIN_{random.randint(1000, 9999)}",
                        'referred_by': referral_code_input if referral_code_input else None,
                        'referral_points': 0,
                        'academy_progress': {'Cleansing': False, 'Anti-aging': False, 'Acne-care': False, 'Diet': False, 'Mental Health': False, 'Masterclass: Peptides & Barrier Repair': False}, # Updated keys
                        'is_expert': False
                    }
                    
                    if referral_code_input:
                        referrer_match = st.session_state.users[st.session_state.users['referral_code'] == referral_code_input]
                        if not referrer_match.empty:
                            referrer_idx = referrer_match.index[0]
                            st.session_state.users.loc[referrer_idx, 'referral_points'] += 50
                            st.success(f"Signed up! You were referred. Referrer earned 50 points.")
                        else:
                            st.warning("Referral code invalid, continuing signup.")
                    
                    st.session_state.users.loc[len(st.session_state.users)] = new_user_data
                    st.success("Account created successfully! Please log in.")
                    
                    st.session_state.login_email = signup_email
                    st.session_state.login_password = signup_password
                    st.session_state.page = 'login'
                    st.rerun()

# --- 6. PAGE IMPLEMENTATIONS ---

def page_dashboard(user):
    st.header(f"Welcome back, {user['name']} 👋")
    st.caption(f"Your Current Plan: **{user['plan']}**")
    
    st.markdown("---")
    
    col1, col2, col3 = st.columns(3)
    
    # Quick Skin Analysis shortcut
    with col1:
        st.markdown(f'<div class="card-custom bg-pastel-blue">', unsafe_allow_html=True)
        st.subheader("🔬 Quick Analysis")
        st.write("Upload a photo for instant skin feedback.")
        if st.button("Start Analysis", key="dash_analyze"):
            set_page('analyzer')
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
        
    # Academy learning progress
    progress_data = user['academy_progress']
    completed_count = sum(progress_data.values())
    total_count = len(progress_data)
    progress_percent = int((completed_count / total_count) * 100)
    
    with col2:
        st.markdown(f'<div class="card-custom bg-pastel-green">', unsafe_allow_html=True)
        st.subheader("📚 Academy Progress")
        st.write(f"Modules Completed: **{completed_count} / {total_count}**")
        st.progress(progress_percent)
        if st.button("Continue Learning", key="dash_academy"):
            set_page('academy')
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    # Forum trending questions
    trending_post = st.session_state.forum_posts.sort_values(by='upvotes', ascending=False).iloc[0]
    
    with col3:
        st.markdown(f'<div class="card-custom bg-pastel-pink">', unsafe_allow_html=True)
        st.subheader("💬 Trending Topic")
        st.write(f"**{trending_post['title']}**")
        st.write(f"Upvotes: {trending_post['upvotes']}")
        if st.button("View Post", key="dash_forum"):
            st.session_state.forum_current_view = trending_post['id'] # Directly go to detail view
            set_page('forum')
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("---")
    
    # Upcoming Consultation Booking & Referrals (bottom row)
    
    col4, col5 = st.columns(2)
    
    with col4:
        st.subheader("📅 Upcoming Consultations")
        user_bookings = st.session_state.bookings[st.session_state.bookings['user_email'] == user['email']]
        if not user_bookings.empty:
            latest_booking = user_bookings.iloc[-1]
            st.info(f"You have a **{latest_booking['type']}** consultation with **{latest_booking['expert_name']}** on **{latest_booking['date_time']}**.")
        else:
            st.info("No upcoming bookings.")
        if st.button("Book Now", key="dash_consult"):
            set_page('consult')
            st.rerun()
            
    with col5:
        st.subheader("🌟 Referral Rewards")
        st.write(f"Current Points: **{user['referral_points']}**")
        st.write("Refer friends to earn discounts!")
        if st.button("Go to Rewards", key="dash_referral"):
            set_page('referrals')
            st.rerun()

# --- Skin Analyzer (Enhanced with AI Score) ---

def page_analyzer(user):
    st.header("Skin Analyzer & History")
    st.caption("Upload your photo and provide lifestyle details for a deep, personalized analysis.")
    
    user_email = user['email']
    user_history = st.session_state.analysis_history[st.session_state.analysis_history['user_email'] == user_email]
    
    st.markdown("---")
    
    # --- A. New Analysis Form ---
    st.subheader("Personalized Analysis Questionnaire")
    
    with st.form("analyzer_form"):
        # 1. Image Upload
        uploaded_file = st.file_uploader("1. Upload a clear, well-lit close-up of your face (no makeup)", type=["jpg", "jpeg", "png"])

        # 2. Detailed Questions (10+ inputs)
        st.markdown("### Please tell us about your skin and lifestyle:")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            age = st.slider("2. Your Age", 18, 70, 30, key='analysis_age')
            gender = st.radio("3. Biological Sex", ['Female', 'Male', 'Other', 'Prefer Not to Say'], key='analysis_gender')
            sleep = st.slider("4. Avg. Sleep (Hours/Night)", 4.0, 10.0, 7.0, step=0.5, key='analysis_sleep')
            
        with col2:
            stress = st.select_slider("5. Stress Level (1=Low, 10=High)", options=list(range(1, 11)), value=5, key='analysis_stress')
            water = st.slider("6. Daily Water Intake (Glasses)", 1, 15, 8, key='analysis_water')
            sun_exposure = st.selectbox("7. Avg. Sun Exposure Per Day (SPF use assumed)", ['< 30 min', '30-60 min', '> 1 hour'], key='analysis_sun')
            
        with col3:
            breakouts = st.selectbox("8. Frequency of Breakouts", ['Never', 'Monthly (Hormonal)', 'Weekly', 'Daily'], key='analysis_breakouts')
            sensitive = st.radio("9. Sensitive to New Products?", ['Yes', 'No'], key='analysis_sensitive')
            t_zone = st.radio("10. T-Zone (Forehead, Nose) Condition", ['Dry/Normal', 'Slightly Oily', 'Very Oily'], key='analysis_tzone')
        
        current_routine = st.text_area("11. List your current skincare steps and products:", key='analysis_routine', height=80)
        primary_goal = st.selectbox("12. Primary Skin Goal:", ['Acne Reduction', 'Anti-Aging / Firming', 'Hydration / Barrier Repair', 'Even Tone / Brightening'], key='analysis_goal')

        submit_button = st.form_submit_button("Run Deep AI Analysis")

    if submit_button:
        if uploaded_file is None:
            st.error("Please upload a photo to proceed with the analysis.")
        else:
            with st.spinner("Analyzing image, processing lifestyle data, and generating personalized report..."):
                time.sleep(3) 
                
                # --- MOCK AI LOGIC (Enhanced with AI Score) ---
                
                if t_zone == 'Very Oily' and breakouts in ['Weekly', 'Daily']:
                    skin_type = 'Oily'
                elif t_zone == 'Dry/Normal' and water < 6:
                    skin_type = 'Dry'
                elif t_zone == 'Slightly Oily' and water >= 6:
                    skin_type = 'Combination'
                else:
                    skin_type = 'Normal'
                    
                acne_score = (['Low', 'Moderate', 'High'])[min(2, ['Never', 'Monthly (Hormonal)', 'Weekly', 'Daily'].index(breakouts))]
                wrinkle_score = 'Low' if age < 35 and sun_exposure == '< 30 min' else ('Moderate' if age < 50 else 'High')
                
                # New Hyper Score Logic (out of 100)
                # Max 100. Deduct points for high stress, poor sleep, high sun exposure, breakouts, wrinkles.
                ai_score = 100 - (stress * 3) - (max(0, 8-sleep) * 5) - (20 if sun_exposure == '> 1 hour' else 10 if sun_exposure == '30-60 min' else 0) - (20 if acne_score == 'High' else 10 if acne_score == 'Moderate' else 0)
                ai_score = max(55, ai_score) # Minimum possible score of 55
                
                report_details = f"Your skin analysis indicates a **{skin_type}** type with a primary tendency towards **{primary_goal}**. The photographic evidence shows {'mild signs of texture irregularity' if skin_type=='Oily' else 'early signs of dehydration'}. The analysis suggests your skin is currently impacted by high **Stress (Level {stress}/10)** and {'suboptimal' if sleep < 7 else 'good'} **Sleep ({sleep} hrs)**, both of which are common triggers for inflammation and accelerated aging. Your routine, while helpful, {'lacks SPF consistency' if sun_exposure == '> 1 hour' else 'could be optimized for oil control' if skin_type == 'Oily' else 'needs a barrier repair component'}."
                
                # Compliance/Non-Compliance Section
                compliance_text = f"""
                ### 🚀 What Happens if You Follow Our Plan: (Achieving Great Skin)
                Within **4-6 weeks**, you will see a significant improvement in **{primary_goal}**. Your skin barrier will strengthen, reducing redness and sensitivity. If your current **Acne Level** is Moderate/High, it should drop to Low, clearing up to **80% of current breakouts**. Your **Wrinkle Level** will stabilize, and fine lines will appear smoother through improved hydration, leading to a radiant, balanced complexion.
                
                ### 🛑 What Happens if You Don't: (The Risks)
                Ignoring this personalized plan, especially given your **Stress Level {stress}/10** and current **Breakout Frequency {breakouts}**, will lead to accelerated collagen breakdown, premature signs of aging, and chronic inflammation. You risk developing **persistent acne scars**, increased **wrinkle depth,** and a compromised, constantly reactive skin barrier, making your skin difficult to manage long-term.
                """
                
                # Article for Immediate Action
                mock_article = f"""
                ## Your Immediate Action Plan: Skincare and Lifestyle Reset
                
                ### Core Skincare Focus:
                Based on your **{skin_type}** skin type and **{sensitive}** sensitivity:
                1.  **Cleansing:** Use a gentle, low-pH cleanser (AM & PM). If you wear makeup or heavy SPF, double cleanse with an oil or balm first.
                2.  **Targeted Treatment:** Introduce ingredients supporting your goal (**{primary_goal}**). We recommend starting a Niacinamide serum (for oil control/brightening) in the morning and a gentle Retinoid at night (if anti-aging is the goal, 2x a week).
                3.  **Protection:** Since your sun exposure is **{sun_exposure}**, a daily, non-negotiable application of SPF 30+ is mandatory. Reapply every 2 hours if exposed for long periods.
                
                ### Lifestyle Adjustments:
                -   **Sleep:** Aim for a consistent 7.5 to 8 hours. Sleep is when skin repairs itself most effectively.
                -   **Stress:** Implement a 10-minute daily mindfulness routine. Your high stress level is directly impacting your skin's inflammatory response.
                -   **Diet:** Focus on increasing your **water intake (currently {water} glasses)** and consuming Omega-3 rich foods (nuts, seeds, fatty fish).
                """
                
                bytes_data = uploaded_file.getvalue()
                b64_image = base64.b64encode(bytes_data).decode('utf-8')
                
                new_analysis = {
                    'user_email': user_email,
                    'date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'image_b64': b64_image,
                    'skin_type': skin_type,
                    'acne_level': acne_score,
                    'wrinkle_level': wrinkle_score,
                    'ai_score': ai_score, # New score added
                    'report_details': report_details,
                    'mock_article': mock_article,
                    'compliance_text': compliance_text
                }
                
                st.session_state.analysis_history.loc[len(st.session_state.analysis_history)] = new_analysis
                user_history = st.session_state.analysis_history[st.session_state.analysis_history['user_email'] == user_email]
                
                st.success("Deep Analysis Complete! See your full report below.")
                
                # --- DISPLAY RESULTS IMMEDIATELY ---
                
                st.subheader("Summary Report")
                col_sum_1, col_sum_2, col_sum_3, col_sum_4 = st.columns(4)
                col_sum_1.metric("Skin Type", skin_type)
                col_sum_2.metric("Acne Level", acne_score)
                col_sum_3.metric("Wrinkle Level", wrinkle_score)
                
                # New Hyper Metric
                col_sum_4.metric("AI Integrity Score", f"{ai_score}%", delta=f"{100-ai_score}% Gap to Ideal")
                
                # Detailed Analysis Section
                st.markdown("---")
                st.subheader("Detailed Skin Health Analysis")
                st.markdown(f'<div class="card-custom bg-pastel-blue">**{report_details}**</div>', unsafe_allow_html=True)
                
                # Compliance Section
                st.markdown("---")
                st.subheader("Your Future Skin Pathway")
                st.markdown(compliance_text)
                
                # Article Section
                st.markdown("---")
                st.subheader("Your Personalized Skincare Article")
                st.markdown(mock_article)

                # Product Recommendations
                st.markdown("---")
                st.subheader("Product Recommendations (Based on Skin Type)")
                rec_list = PRODUCT_RECOMMENDATIONS.get(skin_type, ['General Cleanser', 'Daily Moisturizer', 'SPF'])
                for item in rec_list:
                    st.markdown(f"**- {item}** (Targeting **{skin_type}** skin)")
            
    st.markdown("---")
    
    # --- B. History and Comparison ---
    st.subheader("Analysis History")

    if user_history.empty:
        st.info("No analysis history found. Upload your first photo!")
    else:
        display_history = user_history[['date', 'skin_type', 'acne_level', 'wrinkle_level', 'ai_score']].rename(
            columns={'date': 'Date', 'skin_type': 'Skin Type', 'acne_level': 'Acne', 'wrinkle_level': 'Wrinkles', 'ai_score': 'AI Score'}
        )
        st.dataframe(display_history, use_container_width=True, hide_index=True)

        st.subheader("Compare Analyses")
        analysis_dates = user_history['date'].tolist()
        
        if len(analysis_dates) >= 2:
            col_a, col_b = st.columns(2)
            
            with col_a:
                analysis_a_date = st.selectbox("Select Analysis A", analysis_dates, index=len(analysis_dates)-1, key='comp_a')
            with col_b:
                analysis_b_date = st.selectbox("Select Analysis B", analysis_dates, index=len(analysis_dates)-2, key='comp_b')
                
            if analysis_a_date != analysis_b_date:
                a_data = user_history[user_history['date'] == analysis_a_date].iloc[0]
                b_data = user_history[user_history['date'] == analysis_b_date].iloc[0]

                st.markdown("### Comparison Results")
                col_c, col_d = st.columns(2)

                def display_comparison(col, data, label):
                    col.subheader(label)
                    try:
                        img_data = base64.b64decode(data['image_b64'])
                        img = Image.open(BytesIO(img_data))
                        col.image(img, caption=label, use_column_width=True)
                    except:
                        col.warning("Image could not be loaded.")
                        
                    col.markdown(f"**Type:** {data['skin_type']}")
                    col.markdown(f"**Acne:** {data['acne_level']}")
                    col.markdown(f"**AI Score:** **{data['ai_score']}%**")
                    col.expander("View Full Report").markdown(data['compliance_text'])

                with col_c:
                    display_comparison(col_c, a_data, analysis_a_date)

                with col_d:
                    display_comparison(col_d, b_data, analysis_b_date)
            else:
                st.warning("Please select two different analysis dates for comparison.")
        elif len(analysis_dates) == 1:
            st.info("You need at least two analyses to use the comparison feature.")

# --- Academy: Learning Hub (Hyper Level Update) ---

def page_academy(user):
    st.header("Academy: Learning Hub")
    
    user_progress = user['academy_progress']
    user_email = user['email']
    
    completed_count = sum(user_progress.values())
    total_count = len(user_progress)
    progress_percent = int((completed_count / total_count) * 100)
    
    # Certification Logic
    user_certs = st.session_state.certifications.get(user_email, [])

    st.subheader("Your Learning Progress")
    col_p1, col_p2 = st.columns([3, 1])
    with col_p1:
        st.progress(progress_percent, text=f"{completed_count}/{total_count} Modules Completed")
    with col_p2:
        st.metric("Certifications", len(user_certs))
    st.markdown("---")

    selected_category = st.selectbox("Select a Learning Module", list(ACADEMY_CONTENT.keys()), key='academy_cat')
    content = ACADEMY_CONTENT[selected_category]
    
    # Check Masterclass Gating
    is_masterclass = content.get('is_pro_masterclass', False)
    if is_masterclass and not is_pro(user):
        st.error("🔒 **Masterclass Locked:** This exclusive content requires the **Pro** or **Premium** plan.", icon="🔒")
        if st.button("Upgrade to Unlock Masterclass"):
            set_page('pricing')
            st.rerun()
        st.stop() # Stop rendering the rest of the page content

    is_completed = user_progress.get(selected_category, False)

    st.subheader(f"Module: {selected_category}")
    
    if is_masterclass:
        st.markdown(f'<p style="color: {BLUE_SOFT}; font-weight: bold;">💎 Pro/Premium Masterclass</p>', unsafe_allow_html=True)
        
    if is_completed:
        st.success("✅ Module Completed")
    else:
        st.warning("⏳ Module Pending")
    
    tab1, tab2, tab3 = st.tabs(["Video Lesson", "In-Depth Article", "Interactive Quiz"])

    with tab1:
        st.subheader("Video Lesson")
        st.video(content['link'])

    with tab2:
        st.subheader("Article")
        st.markdown(content['article'])
        
    with tab3:
        st.subheader("Module Quiz")
        st.info("Test your knowledge! You must score **100%** to earn a certificate.")
        
        quiz_data = content['quizzes']
        quiz_score = 0
        total_questions = len(quiz_data)
        
        with st.form(f"quiz_form_{selected_category}"):
            user_answers = {}
            for i, (q_key, q_data) in enumerate(quiz_data.items()):
                user_answers[q_key] = st.radio(
                    f"**{i+1}.** {q_data['text']}", 
                    q_data['options'], 
                    key=f"{selected_category}_{q_key}"
                )
            
            submit_quiz = st.form_submit_button("Submit Quiz")
            
            if submit_quiz:
                correct_answers = 0
                for q_key, q_data in quiz_data.items():
                    if user_answers[q_key] == q_data['answer']:
                        st.success(f"Q{i+1}: Correct!")
                        correct_answers += 1
                    else:
                        st.error(f"Q{i+1}: Incorrect. The correct answer is **{q_data['answer']}**.")
                
                final_score = int((correct_answers / total_questions) * 100)
                
                st.session_state.quiz_scores.loc[len(st.session_state.quiz_scores)] = {
                    'user_email': user_email,
                    'quiz_category': selected_category,
                    'score': final_score,
                    'date': datetime.now().strftime("%Y-%m-%d")
                }
                
                st.subheader(f"Your Score: {final_score}%")
                
                if final_score == 100 and not is_completed:
                    st.success(f"🎉 **Certificate Earned!** You passed and completed the **{selected_category}** module.")
                    user_progress[selected_category] = True
                    update_user_data('academy_progress', user_progress)
                    
                    if user_email not in st.session_state.certifications:
                        st.session_state.certifications[user_email] = []
                    st.session_state.certifications[user_email].append(selected_category)
                    st.rerun()
                elif final_score < 100:
                    st.error(f"Keep practicing! You need 100% to complete the module.")
    
    st.markdown("---")
    st.subheader("My Certifications")
    if user_certs:
        for cert in user_certs:
            st.markdown(f"**🏆 Certified in {cert}**")
    else:
        st.info("Complete a module quiz with 100% to earn your first certification!")

# --- Community Forum (Enhanced) ---

def page_forum(user):
    st.header("Community Forum")
    
    # Main Content Area
    if 'forum_current_view' not in st.session_state:
        st.session_state.forum_current_view = None
        
    if st.session_state.forum_current_view:
        # --- Post Detail View ---
        post_id = st.session_state.forum_current_view
        
        # Check if post still exists
        post_match = st.session_state.forum_posts[st.session_state.forum_posts['id'] == post_id]
        if post_match.empty:
            st.error("This post no longer exists.")
            st.session_state.forum_current_view = None
            st.rerun()
        
        post = post_match.iloc[0]
        idx = post_match.index[0]
        
        st.button("← Back to All Posts", on_click=lambda: st.session_state.update(forum_current_view=None))
        st.title(post['title'])
        st.caption(f"Category: **{post['category']}** | Posted by: **{post['user_email'].split('@')[0]}** {'(Expert Verified)' if post['is_expert'] else ''}")
        
        st.markdown(f'<div class="card-custom bg-pastel-blue" style="padding: 20px;">{post["content"]}</div>', unsafe_allow_html=True)
        
        # Upvote/Like functionality (mocked)
        if st.button(f"👍 Upvote ({post['upvotes']})", key=f"upvote_{post['id']}"):
            st.session_state.forum_posts.loc[idx, 'upvotes'] += 1
            st.rerun()

        st.markdown("---")
        
        # Replies Section
        st.subheader(f"Replies ({len(post['replies'])})")
        
        if post['replies']:
            for reply in post['replies']:
                is_expert_reply = st.session_state.users['name'].str.contains(reply['user']).any() and st.session_state.users[st.session_state.users['name'] == reply['user']].iloc[0]['is_expert']
                
                reply_color = PASTEL_GREEN if is_expert_reply else CARD_BG
                reply_border = f"3px solid {BLUE_SOFT}" if is_expert_reply else f"1px solid {BLUE_SOFT}20"
                
                st.markdown(f"""
                <div class="card-custom" style="padding: 15px; margin-left: 20px; background-color: {reply_color}; border-left: {reply_border};">
                    <p style="font-weight: 600; margin: 0;">{reply['user']} says: {'(Expert)' if is_expert_reply else ''}</p>
                    <p style="margin: 5px 0 0 0; font-style: italic;">{reply['text']}</p>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No replies yet. Be the first!")
            
        # Add Reply Form
        st.subheader("Add a Reply")
        with st.form(f"reply_form_{post['id']}"):
            reply_text = st.text_area("Your Reply", key=f"reply_text_{post['id']}")
            
            if st.form_submit_button("Submit Reply"):
                if reply_text:
                    # Retrieve the current replies list
                    replies = st.session_state.forum_posts.loc[idx, 'replies']
                    
                    # Ensure it is treated as a list (in case it was mistakenly stored otherwise)
                    if not isinstance(replies, list):
                        replies = []
                        
                    new_reply = {'user': user['name'], 'text': reply_text}
                    replies.append(new_reply)
                    
                    # Update the DataFrame
                    st.session_state.forum_posts.loc[idx, 'replies'] = replies
                    st.success("Reply posted!")
                    st.rerun()
                else:
                    st.error("Reply cannot be empty.")
            
    else:
        # --- Post List View ---
        
        # New Post Form
        st.subheader("Post a New Question")
        if is_pro(user):
            with st.expander("Write a New Post"):
                with st.form("new_post_form"):
                    post_title = st.text_input("Title", max_chars=100)
                    post_category = st.selectbox("Category", ['Anti-aging', 'Acne-care', 'Diet', 'General', 'Products'])
                    post_content = st.text_area("Your Question/Content")
                    
                    if st.form_submit_button("Submit Post"):
                        if post_title and post_content:
                            new_id = st.session_state.forum_posts['id'].max() + 1 if not st.session_state.forum_posts.empty else 1
                            new_post = {
                                'id': new_id,
                                'user_email': user['email'],
                                'category': post_category,
                                'title': post_title,
                                'content': post_content,
                                'upvotes': 0,
                                'replies': [],
                                'is_expert': user['is_expert'] # Use the user's mock expert status
                            }
                            st.session_state.forum_posts.loc[len(st.session_state.forum_posts)] = new_post
                            st.success("Post submitted successfully!")
                            st.rerun()
                        else:
                            st.error("Please fill in the title and content.")
        else:
            st.warning("🔒 **Upgrade to Pro or Premium** to post new questions in the forum.", icon="🔒")
            st.button("View Plans", on_click=lambda: set_page('pricing'))
            
        st.markdown("---")
        st.subheader("All Community Posts")
        
        # Filter and Search inputs
        col_s1, col_s2, col_s3 = st.columns([1, 1, 1])
        with col_s1:
            search_query = st.text_input("Search Posts", key='forum_search_main')
        with col_s2:
            filter_category = st.selectbox("Filter by Category", ['All'] + ['Anti-aging', 'Acne-care', 'Diet', 'General', 'Products'], key='forum_filter_main')
        with col_s3:
            filter_type = st.selectbox("Filter by Post Type", ['All', 'Normal Posts', 'Expert Verified'], key='forum_filter_type')

        
        filtered_posts = st.session_state.forum_posts
        
        if filter_category != 'All':
            filtered_posts = filtered_posts[filtered_posts['category'] == filter_category]
            
        if filter_type == 'Expert Verified':
            filtered_posts = filtered_posts[filtered_posts['is_expert'] == True]
        elif filter_type == 'Normal Posts':
            filtered_posts = filtered_posts[filtered_posts['is_expert'] == False]
            
        if search_query:
            filtered_posts = filtered_posts[
                filtered_posts['title'].str.contains(search_query, case=False) |
                filtered_posts['content'].str.contains(search_query, case=False)
            ]
            
        if filtered_posts.empty:
            st.info("No posts match your search or filter criteria.")
        else:
            # Sort by upvotes (trending)
            filtered_posts = filtered_posts.sort_values(by='upvotes', ascending=False)
            
            for _, post in filtered_posts.iterrows():
                col_post_1, col_post_2 = st.columns([4, 1])
                
                with col_post_1:
                    is_expert_tag = " [**Expert**]" if post['is_expert'] else ""
                    st.markdown(f"#### [{post['title']}]", unsafe_allow_html=True)
                    st.caption(f"Category: {post['category']} | Posted by: {post['user_email'].split('@')[0]}{is_expert_tag} | Replies: {len(post['replies'])}")
                
                with col_post_2:
                    st.markdown(f"**{post['upvotes']}** Upvotes")
                    if st.button("View", key=f"view_post_{post['id']}"):
                        st.session_state.forum_current_view = post['id']
                        set_page('forum')
                        st.rerun()
                st.markdown("---")


def page_consult(user):
    st.header("Consult an Expert")
    st.caption("Book a session with a certified dermatologist or skin health coach.")
    
    st.markdown("---")
    
    # Mock Experts and slots
    EXPERTS = {
        'Dr. Evelyn Reed (Dermatologist)': 'Premium',
        'Coach Maya (Skin Coach)': 'Pro',
        'Nurse Ben (Acne Specialist)': 'Free',
        'Dr. Anya Sharma (Clinical Derm)': 'Premium Pro'
    }
    
    # --- Booking System (Unchanged) ---
    st.subheader("Book a Session")
    
    with st.form("booking_form"):
        st.markdown("**1. Select Expert & Type**")
        
        # Filter expert options based on user's plan
        expert_options = []
        for name, plan in EXPERTS.items():
            if plan == 'Free' or \
               (plan == 'Pro' and user['plan'] in ['Pro', 'Premium', 'Premium Pro']) or \
               (plan == 'Premium' and user['plan'] in ['Premium', 'Premium Pro']) or \
               (plan == 'Premium Pro' and user['plan'] == 'Premium Pro'):
                expert_options.append(f"{name} (Plan: {plan})")
        
        if not expert_options:
            st.warning("You need a higher plan to book any expert.")
            st.stop()
            
        selected_expert_str = st.selectbox("Expert", expert_options, key='booking_expert')
        selected_expert_name = selected_expert_str.split('(')[0].strip()
        
        selected_type = st.radio("Consultation Type", ['Video Call', 'Chat'], key='booking_type')

        st.markdown("**2. Select Date & Time**")
        selected_date = st.date_input("Date", datetime.now(), min_value=datetime.now())
        selected_time = st.time_input("Time", datetime.now().time())
        
        expert_plan_required = [plan for name, plan in EXPERTS.items() if name == selected_expert_name][0]
        
        can_book = (
            (expert_plan_required == 'Free') or 
            (expert_plan_required == 'Pro' and user['plan'] in ['Pro', 'Premium', 'Premium Pro']) or
            (expert_plan_required == 'Premium' and user['plan'] in ['Premium', 'Premium Pro']) or
            (expert_plan_required == 'Premium Pro' and user['plan'] == 'Premium Pro')
        )
        
        submit_booking = st.form_submit_button("Confirm Booking")
        
        if submit_booking:
            if not can_book:
                st.error(f"You need the **{expert_plan_required}** plan to book a session with {selected_expert_name}.")
            else:
                date_time_str = f"{selected_date} at {selected_time.strftime('%H:%M')}"
                new_booking = {
                    'user_email': user['email'],
                    'date_time': date_time_str,
                    'type': selected_type,
                    'expert_name': selected_expert_name
                }
                st.session_state.bookings.loc[len(st.session_state.bookings)] = new_booking
                st.success(f"Booking confirmed with {selected_expert_name} for {date_time_str} ({selected_type}).")
                st.rerun()

    st.markdown("---")
    
    # --- Live Chat (Premium Feature - Unchanged) ---
    st.subheader("Premium Live Chat")
    
    if user['plan'] in ['Premium', 'Premium Pro']:
        st.success("You have access to 24/7 Live Chat with a Dermatologist!")
        st.info("Mock Chat System:")
        
        if 'mock_chat_history' not in st.session_state:
            st.session_state.mock_chat_history = [
                {"role": "Derm", "text": "Welcome! I'm Dr. Evelyn. How can I help you with your skin today?"}
            ]
            
        chat_container = st.container(height=300)
        
        with chat_container:
            for message in st.session_state.mock_chat_history:
                if message['role'] == 'Derm':
                    st.chat_message("assistant", avatar="🧑‍⚕️").write(message['text'])
                else:
                    st.chat_message("user", avatar="👤").write(message['text'])
        
        user_input = st.chat_input("Ask a question to the Dermatologist...")
        
        if user_input:
            st.session_state.mock_chat_history.append({"role": "User", "text": user_input})
            with st.spinner("Dermatologist is typing..."):
                time.sleep(1)
                mock_response = "Thank you for sharing. Based on what you've described, I recommend checking your routine for potential irritants. Specifically, try incorporating a gentle barrier repair cream every evening. For a more detailed plan, please book a video call."
                st.session_state.mock_chat_history.append({"role": "Derm", "text": mock_response})
            st.rerun()
            
    else:
        st.warning("🔒 Upgrade to **Premium** or **Premium Pro** for 24/7 Live Chat with a Dermatologist.", icon="🔒")
        if st.button("View Premium Plans", key="chat_to_pricing"):
            set_page('pricing')
            st.rerun()


def page_pricing(user):
    st.header("Subscription Plans")
    st.caption(f"Your current plan: **{user['plan']}**")

    # Display only the first 3 columns, if Premium Pro is added later, it will be skipped
    cols = st.columns(len(PLANS))

    for i, (plan_name, data) in enumerate(PLANS.items()):
        with cols[i]:
            
            # Use custom HTML for attractive pricing cards
            st.markdown(f"""
            <div class="card-custom" style="background-color: {data['color']}; text-align: center; padding: 25px;">
                <h3 style="color: {BLUE_SOFT}; margin-top: 0;">{plan_name}</h3>
                <h1 style="color: {TEXT_COLOR}; margin: 5px 0 15px 0;">{data['price']}</h1>
                
                <ul style="list-style-type: none; padding: 0; text-align: left;">
                    {''.join([f'<li style="margin-bottom: 8px;">✅ {f}</li>' for f in data['features']])}
                </ul>
            """, unsafe_allow_html=True)
            
            # Button Logic
            if user['plan'] == plan_name:
                st.button("Current Plan", disabled=True, key=f"plan_{plan_name}_current", use_container_width=True)
            elif plan_name == 'Free':
                if user['plan'] != 'Free':
                     if st.button("Downgrade to Free", key=f"plan_{plan_name}_downgrade", use_container_width=True):
                         update_user_data('plan', 'Free')
                         st.success("You have downgraded to the Free plan.")
                         st.rerun()
                else:
                    st.button("Free Plan", disabled=True, key=f"plan_{plan_name}_disabled", use_container_width=True)
            else:
                if st.button(f"Upgrade to {plan_name}", key=f"plan_{plan_name}_upgrade", use_container_width=True):
                    st.session_state.checkout_plan = plan_name
                    set_page('checkout')
                    st.rerun()
                    
            st.markdown("</div>", unsafe_allow_html=True)


def page_checkout():
    plan_name = st.session_state.get('checkout_plan', 'Pro')
    plan_price_str = PLANS[plan_name]['price'].replace('/mo', '').replace('₹', '')
    plan_price = float(plan_price_str) # Simple conversion for display

    st.header(f"Checkout: {plan_name} Plan")
    st.caption("Mock Payment Gateway (Stripe Sandbox Simulation)")

    with st.form("payment_form"):
        st.subheader("Payment Details")
        st.text_input("Card Number", value="4242 4242 4242 4242", disabled=True)
        col1, col2 = st.columns(2)
        with col1:
            st.text_input("Expiry Date (MM/YY)", value="12/26", disabled=True)
        with col2:
            st.text_input("CVC", value="123", disabled=True, type='password')
        
        st.markdown("---")
        
        st.checkbox("Save card for future payments", value=True, disabled=True)
        
        if st.form_submit_button(f"Pay ₹{plan_price:.2f} and Get {plan_name}"):
            with st.spinner("Processing payment..."):
                time.sleep(2)
                update_user_data('plan', plan_name)
                st.success(f"Payment successful! You are now a **{plan_name}** user.")
                del st.session_state.checkout_plan
                set_page('dashboard')
                st.rerun()

# --- Referral & Rewards (Enhanced) ---

def page_referrals(user):
    st.header("Referral & Rewards Hub")
    st.caption("Share the skin love, earn exclusive points, and unlock benefits!")
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Your Referral Code")
        st.markdown(f'<div class="card-custom bg-pastel-blue" style="text-align: center; border: 2px dashed {BLUE_SOFT};"><h3>{user["referral_code"]}</h3></div>', unsafe_allow_html=True)
        
        st.caption("Share this code or link with friends for instant rewards.")
        st.markdown(f"Share Link: `https://skinova.ai/signup?ref={user['referral_code']}`")
        
    with col2:
        st.subheader("Points & Redemption")
        
        referred_count = st.session_state.users[st.session_state.users['referred_by'] == user['referral_code']].shape[0]
        
        st.metric("Current Points", user['referral_points'], delta=f"Total Referrals: {referred_count}")

    st.markdown("---")
    
    # Redemption Section
    st.subheader("Redeem Points for Discounts")
    
    max_redeemable = int(user['referral_points'] / 100) * 100
    max_discount = int(user['referral_points'] / 100) * 10
    
    st.info(f"💰 **Rewards Exchange Rate:** 100 Points = ₹10 Discount. Max available discount: **₹{max_discount:.2f}**.")
    
    points_to_redeem = st.slider("Select Points to Redeem (in 100 increments)", 
                                 min_value=0, 
                                 max_value=max_redeemable, 
                                 step=100, 
                                 key='redeem_slider')
                                 
    if st.button(f"Redeem {points_to_redeem} Points for ₹{(points_to_redeem/100)*10:.2f} Discount"):
        if points_to_redeem > 0:
            discount_amount = (points_to_redeem / 100) * 10
            
            new_points = user['referral_points'] - points_to_redeem
            update_user_data('referral_points', new_points)
            
            st.success(f"Successfully redeemed **{points_to_redeem} points** for a **₹{discount_amount:.2f} subscription discount**! Points remaining: {new_points}.")
            st.rerun()
        else:
            st.warning("Please select points to redeem.")

    st.markdown("---")

    # Mock Leaderboard (Professional Look)
    st.subheader("Referral Leaderboard")
    
    # Calculate referrals per user
    referral_counts = st.session_state.users.groupby('referred_by').size().reset_index(name='Referrals')
    
    leaderboard = st.session_state.users[['name', 'email', 'referral_points']].copy()
    
    leaderboard = leaderboard.merge(referral_counts, left_on='referral_code', right_on='referred_by', how='left').fillna(0)
    
    leaderboard['Referrals'] = leaderboard['Referrals'].astype(int)
    leaderboard = leaderboard[['name', 'Referrals', 'referral_points']].sort_values(by=['Referrals', 'referral_points'], ascending=False).reset_index(drop=True)
    leaderboard.index += 1 # 1-based indexing for rank
    
    st.dataframe(leaderboard.rename(columns={'name': 'User Name', 'referral_points': 'Total Points'}), use_container_width=True)

# --- Diet & Mental Health Section (Hyper Level Update) ---

def page_diet(user):
    st.header("Holistic Health: Diet, Lifestyle & Exercise")
    st.caption("Get a hyper-personalized plan to nourish your skin and mind.")
    
    tab_plan, tab_wellbeing = st.tabs(["Personalized Health Plan", "Mental Well-being"])
    
    user_email = user['email']
    
    with tab_plan:
        st.subheader("Custom Health Blueprint Generator")
        
        # Check if the user has generated a plan previously (simplified check)
        if 'health_plan' not in st.session_state or user_email not in st.session_state.health_plan:
             st.session_state.health_plan = st.session_state.get('health_plan', {})
             
             # --- Hyper Level Questionnaire ---
             with st.form("hyper_health_form"):
                st.markdown("### 1. Dietary & Health Profile")
                col_d1, col_d2, col_d3 = st.columns(3)
                
                with col_d1:
                    skin_concern = st.selectbox("Primary Skin Concern", ['Acne', 'Dryness/Eczema', 'Anti-aging', 'Redness/Sensitivity'], key='diet_concern')
                    dietary_restriction = st.multiselect("Dietary Restrictions", ['Gluten-free', 'Dairy-free', 'Vegan', 'Keto', 'Vegetarian', 'None'], default='None', key='diet_restriction')
                with col_d2:
                    allergies = st.text_input("Known Food Allergies (e.g., Peanuts, Shellfish)", key='diet_allergies')
                    gut_health = st.radio("Do you experience frequent bloating/digestive issues?", ['Yes', 'No'], key='diet_gut')
                with col_d3:
                    current_weight = st.number_input("Current Weight (kg)", min_value=30, max_value=200, value=70, key='diet_weight')
                    target_goal = st.selectbox("Primary Health Goal", ['Maintain Weight', 'Lose Weight', 'Gain Muscle'], key='diet_goal')
                
                st.markdown("### 2. Lifestyle & Exercise")
                col_l1, col_l2 = st.columns(2)
                
                with col_l1:
                    activity_level = st.select_slider("Activity Level", options=['Sedentary', 'Lightly Active', 'Moderately Active', 'Very Active'], value='Moderately Active', key='diet_activity')
                    exercise_type = st.multiselect("Favorite Exercise Type", ['Cardio', 'Strength Training', 'Yoga/Pilates', 'None'], key='diet_exercise_type')
                with col_l2:
                    screen_time = st.slider("Avg. Screen Time (Hours/Day)", 1, 12, 6, key='diet_screen_time')
                    alcohol_freq = st.selectbox("Alcohol Consumption Frequency", ['Never', 'Rarely', '1-2 times/week', '3+ times/week'], key='diet_alcohol')

                submit_plan = st.form_submit_button("Generate Hyper-Personalized Plan")
                
                if submit_plan:
                    with st.spinner("Analyzing 20+ data points and generating 3-pillar plan..."):
                        time.sleep(4)
                        
                        # --- Mock AI Plan Generation Logic ---
                        plan_data = {
                            'skin_focus': f"Targeting **{skin_concern}** with an anti-inflammatory and barrier-support approach.",
                            'diet_plan': "A high-fiber, antioxidant-rich plan. Focus on Omega-3 fatty acids and minimizing simple sugars, which cause inflammation. Given your restrictions, we prioritize plant-based protein (lentils/beans) and healthy fats (avocado, nuts).",
                            'exercise_plan': f"Recommendation: 30 minutes of {exercise_type[0] if exercise_type and exercise_type[0] != 'None' else 'brisk walking'} daily. Maintain a **{activity_level}** lifestyle to support circulation and reduce cortisol.",
                            'lifestyle_plan': f"Reduce **Screen Time** by 1 hour (currently {screen_time} hrs). Implement a 10-minute nightly wind-down routine to improve sleep quality. Limit **Alcohol** to 1 serving max when consuming."
                        }
                        
                        st.session_state.health_plan[user_email] = plan_data
                        st.success("Plan Generated! View your personalized blueprint below.")
                        st.rerun()
        
        # --- Display Generated Plan ---
        if user_email in st.session_state.health_plan:
            plan = st.session_state.health_plan[user_email]
            
            st.markdown("---")
            st.subheader("✅ Your Hyper-Personalized 3-Pillar Plan")
            
            col_plan_1, col_plan_2, col_plan_3 = st.columns(3)
            
            with col_plan_1:
                st.markdown(f'<div class="card-custom bg-pastel-green"><h4>🥗 DIET & NUTRITION</h4><p style="font-weight: bold;">{plan["skin_focus"]}</p> <p>{plan["diet_plan"]}</p></div>', unsafe_allow_html=True)
            
            with col_plan_2:
                st.markdown(f'<div class="card-custom bg-pastel-blue"><h4>🏃 EXERCISE & FITNESS</h4><p style="font-weight: bold;">Goal: {plan.get("target_goal", "Maintain Weight")}</p> <p>{plan["exercise_plan"]}</p></div>', unsafe_allow_html=True)

            with col_plan_3:
                st.markdown(f'<div class="card-custom bg-pastel-pink"><h4>🧠 LIFESTYLE & SLEEP</h4><p style="font-weight: bold;">Focus: Stress Reduction & Digital Detox</p> <p>{plan["lifestyle_plan"]}</p></div>', unsafe_allow_html=True)
                
            if st.button("Regenerate Plan (Warning: Overwrites Current Plan)", key='regenerate_plan'):
                del st.session_state.health_plan[user_email]
                st.rerun()

    with tab_wellbeing:
        st.subheader("Mental Well-being Section")
        st.write("Stress and anxiety directly impact the severity of acne and inflammation. Use these tools to achieve balance.")
        
        st.markdown("---")
        
        st.info("Guided Meditation (10-Minute Skin-Calming Session)")
        st.video('https://www.youtube.com/embed/inpFGEy5w-8')
        
        st.info("Breathing Exercises for High-Stress Moments")
        st.video('https://www.youtube.com/embed/UXM-rKzJ7h8')
        
        st.markdown("---")
        
        st.subheader("Daily Stress Tracker (Mock)")
        st.markdown("""
            Use this tool (in the full app) to track your daily stress levels and see their correlation with your weekly skin analyzer results.
        """)

def page_settings(user):
    st.header("Settings & Extras")
    
    st.subheader("Profile")
    st.write(f"Name: **{user['name']}**")
    st.write(f"Email: **{user['email']}**")
    st.write(f"Plan: **{user['plan']}**")
    st.caption("Note: For simplicity, user details cannot be edited in this mock app.")

    st.markdown("---")
    
    st.subheader("App Appearance")
    is_dark = st.session_state.get('dark_mode', False)
    
    if st.checkbox("Enable Dark Mode", value=is_dark, key='dark_mode_toggle'):
        st.session_state.dark_mode = True
    else:
        st.session_state.dark_mode = False
        
    st.rerun()

    st.markdown("---")
    
    st.subheader("🔊 Voice-based Skin Tips")
    st.caption("Ask our Mock AI for a quick tip (e.g., 'What is the best way to clean my face?')")
    
    tip_input = st.text_input("Type your voice command query here...", key='voice_tip_query')
    
    if st.button("Record/Ask for Tip (Mock)"):
        if tip_input:
            with st.spinner("Analyzing voice tone and generating personalized tip..."):
                time.sleep(1.5)
                if 'clean' in tip_input.lower() or 'wash' in tip_input.lower():
                    tip_response = "Voice Tip: We suggest trying the 'double cleanse' method, especially in the evening, to effectively remove sunscreen and environmental pollutants."
                elif 'moisturizer' in tip_input.lower():
                    tip_response = "Voice Tip: Always apply your moisturizer to slightly damp skin to lock in maximum hydration!"
                else:
                    tip_response = "Voice Tip: For general skin health, remember to apply a broad-spectrum SPF 30+ every single morning, rain or shine!"
                    
                st.info(f"Mock AI Response: **{tip_response}**")
        else:
            st.warning("Please type a question for the mock AI.")

    st.markdown("---")

    st.subheader("✨ Future AR Try-On (Premium Pro Exclusive)")
    st.markdown(f"""
    <div class="card-custom bg-pastel-yellow" style="text-align: center; padding: 30px;">
        <h4>AR Try-On Placeholder</h4>
        <p>This feature allows **Premium Pro** users to virtually try on makeup and simulate future skin changes based on our recommended routines.</p>
        <p><b>Status: Coming Soon!</b></p>
    </div>
    """, unsafe_allow_html=True)


# --- 7. MAIN APP EXECUTION ---

def main():
    st.set_page_config(page_title="SkinovaAi", layout="wide", initial_sidebar_state="expanded")
    init_session_state()
    set_app_styles() 
    
    if st.session_state.logged_in:
        user = get_current_user_data()
        
        # 2. Sidebar Navigation (FIXED & UNCHANGED UI)
        with st.sidebar:
            st.title("SkinovaAi")
            
            PAGES = {
                'dashboard': '🏠 Dashboard',
                'analyzer': '🔬 Skin Analyzer',
                'academy': '📚 Academy',
                'forum': '💬 Community Forum',
                'consult': '📅 Consult an Expert',
                'pricing': '💰 Plans & Pricing',
                'referrals': '🌟 Referrals',
                'diet': '🍎 Diet & Health', # Renamed to reflect the new focus
                'settings': '⚙️ Settings'
            }
            
            for page_key, page_title in PAGES.items():
                is_selected = st.session_state.page == page_key
                
                st.button(
                    page_title, 
                    key=f"nav_{page_key}", 
                    on_click=set_page, 
                    args=(page_key,),
                    use_container_width=True,
                    type='primary' if is_selected else 'secondary'
                )

            st.markdown("---")
            
            if st.button("Log Out", use_container_width=True):
                st.session_state.logged_in = False
                st.session_state.current_user_email = None
                st.session_state.page = 'login'
                st.rerun()
                
            st.markdown(f"<p style='text-align: center; font-size: 0.8em; opacity: 0.7;'>User: {user['email'].split('@')[0]}</p>", unsafe_allow_html=True)

        # 3. Page Routing
        if st.session_state.page == 'dashboard':
            page_dashboard(user)
        elif st.session_state.page == 'analyzer':
            page_analyzer(user)
        elif st.session_state.page == 'academy':
            page_academy(user)
        elif st.session_state.page == 'forum':
            page_forum(user)
        elif st.session_state.page == 'consult':
            page_consult(user)
        elif st.session_state.page == 'pricing':
            page_pricing(user)
        elif st.session_state.page == 'checkout':
            page_checkout()
        elif st.session_state.page == 'referrals':
            page_referrals(user)
        elif st.session_state.page == 'diet':
            page_diet(user)
        elif st.session_state.page == 'settings':
            page_settings(user)
        
    else:
        # 4. Authentication Page
        auth_page()
    
if __name__ == "__main__":
    main()
