import streamlit as st
import pandas as pd
import hashlib
import os
import json
from google import genai
from google.genai import types
import time

# Initialize Gemini client
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY", "default_key"))

# Constants
USER_DATA_FILE = "users.csv"
DOMAINS = [
    "Web Development", "Mobile App Development", "Data Science & Analytics",
    "Machine Learning & AI", "Game Development", "Desktop Applications",
    "DevOps & Cloud", "Cybersecurity", "Blockchain & Cryptocurrency",
    "IoT & Hardware"
]


def initialize_session_state():
    """Initialize all session state variables"""
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'username' not in st.session_state:
        st.session_state.username = ""
    if 'page' not in st.session_state:
        st.session_state.page = "landing"
    if 'selected_domain' not in st.session_state:
        st.session_state.selected_domain = ""
    if 'projects' not in st.session_state:
        st.session_state.projects = []
    if 'selected_project' not in st.session_state:
        st.session_state.selected_project = None
    if 'project_steps' not in st.session_state:
        st.session_state.project_steps = []
    if 'current_step' not in st.session_state:
        st.session_state.current_step = 0
    if 'step_completed' not in st.session_state:
        st.session_state.step_completed = []


def hash_password(password):
    """Hash a password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()


def load_users():
    """Load users from CSV file"""
    try:
        if os.path.exists(USER_DATA_FILE):
            return pd.read_csv(USER_DATA_FILE)
        else:
            # Create empty DataFrame with required columns
            df = pd.DataFrame(columns=['username', 'email', 'password_hash'])
            df.to_csv(USER_DATA_FILE, index=False)
            return df
    except Exception as e:
        st.error(f"Error loading user data: {e}")
        return pd.DataFrame(columns=['username', 'email', 'password_hash'])


def save_user(username, email, password):
    """Save a new user to CSV file"""
    try:
        users_df = load_users()
        new_user = pd.DataFrame({
            'username': [username],
            'email': [email],
            'password_hash': [hash_password(password)]
        })
        users_df = pd.concat([users_df, new_user], ignore_index=True)
        users_df.to_csv(USER_DATA_FILE, index=False)
        return True
    except Exception as e:
        st.error(f"Error saving user: {e}")
        return False


def authenticate_user(username, password):
    """Authenticate user credentials"""
    try:
        users_df = load_users()
        user_row = users_df[users_df['username'] == username]
        if len(user_row) == 1:
            stored_hash = user_row.iloc[0]['password_hash']
            return stored_hash == hash_password(password)
        return False
    except Exception as e:
        st.error(f"Error authenticating user: {e}")
        return False


def user_exists(username, email):
    """Check if user already exists"""
    try:
        users_df = load_users()
        return ((users_df['username'] == username) |
                (users_df['email'] == email)).any()
    except Exception as e:
        st.error(f"Error checking user existence: {e}")
        return True


def generate_projects(domain):
    """Generate project suggestions using Gemini API"""
    try:
        prompt = f"""
        Generate few practical project ideas for the domain: {domain}
        
        For each project, provide:
        1. Project name
        2. Brief description (2-3 sentences)
        3. Difficulty level (Beginner/Intermediate/Advanced)
        4. Estimated time to complete
        
        Return the response as a JSON array with objects containing: name, description, difficulty, time_estimate
        """

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"))

        if response.text:
            projects = json.loads(response.text)
            return projects
        return []
    except Exception as e:
        st.error(f"Error generating projects: {e}")
        return []


def generate_project_steps(project_name, project_description):
    """Generate detailed steps for a specific project using Gemini API"""
    try:
        prompt = f"""
        Create a detailed step-by-step guide for the project: {project_name}
        Description: {project_description}
        
        Provide 5-8 clear, actionable steps that a learner can follow.
        For each step, provide:
        1. summary: A brief overview of what this step accomplishes (1-2 sentences)
        2. concepts: Key concepts and technologies involved in this step
        3. theory: Provide a concise and little detailed explanation of the concepts involved and how are they used in this step or in the project. Make sure to explain the theory behind the concepts. make sure to provide the results as bullet points.
        4. process: Detailed explanation of how to complete this step
        5. code_example: Sample code or pseudocode if applicable (optional)
        6. tips: Helpful tips or best practices for this step
        
        Return the response as a JSON array with objects containing: summary, concepts, theory, process, code_example, tips
        """

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"))

        if response.text:
            steps = json.loads(response.text)
            return steps
        return []
    except Exception as e:
        st.error(f"Error generating project steps: {e}")
        return []


def get_ai_assistance(question, project_context, current_step_context):
    """Get AI assistance for user questions"""
    try:
        prompt = f"""
        You are an AI coding mentor helping a student with their project.
        
        Project Context: {project_context}
        Current Step: {current_step_context}
        Student Question: {question}
        
        Provide a helpful, detailed response that:
        1. Directly answers their question
        2. Provides code examples if requested
        3. Explains concepts clearly
        4. Gives practical tips
        5. Encourages continued learning
        
        Keep the response concise but comprehensive.
        """

        response = client.models.generate_content(model="gemini-2.5-flash",
                                                  contents=prompt)

        return response.text if response.text else "I apologize, but I couldn't generate a response. Please try rephrasing your question."
    except Exception as e:
        return f"Error getting AI assistance: {e}"


def landing_page():
    """Display the landing page"""
    st.title("🚀 Your Missing AI Mentor")
    st.subheader("Personalized Project-Based Learning with AI Guidance")

    st.markdown("""
    Welcome to ProjectAI! Our platform combines the power of artificial intelligence with hands-on project learning to help you master new skills and advance your career.
    
    ### What You'll Get:
    - 🎯 **Personalized Project Suggestions** - AI-curated projects based on your chosen domain
    - 📚 **Step-by-Step Guidance** - Detailed breakdowns for every project
    - 🤖 **AI Mentor Support** - Get instant help, code examples, and explanations
    - 📊 **Progress Tracking** - Monitor your learning journey
    - 💡 **Interactive Learning** - Ask questions and get contextual responses
    """)

    col1, col2 = st.columns(2)

    with col1:
        if st.button("🔑 Login", use_container_width=True):
            st.session_state.page = "login"
            st.rerun()

    with col2:
        if st.button("📝 Sign Up", use_container_width=True):
            st.session_state.page = "signup"
            st.rerun()


def login_page():
    """Display the login page"""
    st.title("🔑 Login")

    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        col1, col2 = st.columns(2)
        with col1:
            login_button = st.form_submit_button("Login",
                                                 use_container_width=True)
        with col2:
            if st.form_submit_button("Back to Home", use_container_width=True):
                st.session_state.page = "landing"
                st.rerun()

        if login_button:
            if username and password:
                if authenticate_user(username, password):
                    st.session_state.authenticated = True
                    st.session_state.username = username
                    st.session_state.page = "dashboard"
                    st.success("Login successful!")
                    time.sleep(1)
                    st.rerun()
                else:
                    st.error("Invalid username or password")
            else:
                st.error("Please fill in all fields")

    st.markdown("---")
    st.markdown("Don't have an account?")
    if st.button("Sign Up Here"):
        st.session_state.page = "signup"
        st.rerun()


def signup_page():
    """Display the signup page"""
    st.title("📝 Sign Up")

    with st.form("signup_form"):
        username = st.text_input("Username")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        confirm_password = st.text_input("Confirm Password", type="password")

        col1, col2 = st.columns(2)
        with col1:
            signup_button = st.form_submit_button("Sign Up",
                                                  use_container_width=True)
        with col2:
            if st.form_submit_button("Back to Home", use_container_width=True):
                st.session_state.page = "landing"
                st.rerun()

        if signup_button:
            if username and email and password and confirm_password:
                if password == confirm_password:
                    if not user_exists(username, email):
                        if save_user(username, email, password):
                            st.success("Account created successfully!")
                            st.info("Please login with your credentials")
                            time.sleep(2)
                            st.session_state.page = "login"
                            st.rerun()
                        else:
                            st.error(
                                "Error creating account. Please try again.")
                    else:
                        st.error("Username or email already exists")
                else:
                    st.error("Passwords do not match")
            else:
                st.error("Please fill in all fields")

    st.markdown("---")
    st.markdown("Already have an account?")
    if st.button("Login Here"):
        st.session_state.page = "login"
        st.rerun()


def dashboard():
    """Display the main dashboard"""
    # Header with user info and logout
    col1, col2 = st.columns([3, 1])
    with col1:
        st.title(f"Welcome {st.session_state.username}! 👋")
    with col2:
        if st.button("Logout"):
            # Reset session state
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            initialize_session_state()
            st.rerun()

    st.markdown("---")

    # Domain selection
    if not st.session_state.selected_domain:
        st.subheader("🎯 Choose Your Learning Domain")
        st.markdown("Select a domain to get personalized project suggestions:")

        selected_domain = st.selectbox("Select Domain", [""] + DOMAINS)

        if selected_domain and st.button("Get Project Suggestions",
                                         use_container_width=True):
            st.session_state.selected_domain = selected_domain
            with st.spinner("Generating personalized projects..."):
                projects = generate_projects(selected_domain)
                st.session_state.projects = projects
            st.rerun()

    # Project selection
    elif not st.session_state.selected_project and st.session_state.projects:
        st.subheader(f"📁 Projects for {st.session_state.selected_domain}")

        if st.button("← Choose Different Domain"):
            st.session_state.selected_domain = ""
            st.session_state.projects = []
            st.rerun()

        for i, project in enumerate(st.session_state.projects):
            with st.expander(
                    f"🚀 {project.get('name', 'Project')} - {project.get('difficulty', 'Unknown')} Level"
            ):
                st.write(
                    f"**Description:** {project.get('description', 'No description available')}"
                )
                st.write(
                    f"**Estimated Time:** {project.get('time_estimate', 'Not specified')}"
                )

                if st.button(f"Start This Project", key=f"select_project_{i}"):
                    st.session_state.selected_project = project
                    with st.spinner("Generating project steps..."):
                        steps = generate_project_steps(
                            project.get('name', ''),
                            project.get('description', ''))
                        st.session_state.project_steps = steps
                        st.session_state.current_step = 0
                        st.session_state.step_completed = [False] * len(steps)
                    st.rerun()

    # Project execution
    elif st.session_state.selected_project and st.session_state.project_steps:
        project_workspace()

    else:
        st.info("No projects available. Please try selecting a domain again.")


def project_workspace():
    """Display the project workspace with step-by-step guidance"""
    project = st.session_state.selected_project
    steps = st.session_state.project_steps
    current_step = st.session_state.current_step

    # Header
    col1, col2 = st.columns([3, 1])
    with col1:
        st.title(f"🛠️ {project.get('name', 'Project')}")
    with col2:
        if st.button("← Back to Projects"):
            st.session_state.selected_project = None
            st.session_state.project_steps = []
            st.session_state.current_step = 0
            st.session_state.step_completed = []
            st.rerun()

    # Progress tracking
    completed_steps = sum(st.session_state.step_completed)
    total_steps = len(steps)
    progress = completed_steps / total_steps if total_steps > 0 else 0

    st.progress(progress)
    st.write(f"**Progress:** {completed_steps}/{total_steps} steps completed")

    if total_steps > 0:
        # Current step display
        st.markdown("---")
        st.subheader(f"📋 Step {current_step + 1} of {total_steps}")

        if current_step < len(steps):
            current_step_data = steps[current_step]

            # Display step summary
            if isinstance(current_step_data, dict):
                st.write(
                    f"**Summary:** {current_step_data.get('summary', 'No summary available')}"
                )

                # Display detailed information using expander
                with st.expander("📖 Show Details", expanded=False):

                    # Concepts section
                    if current_step_data.get('concepts'):
                        st.subheader("🧠 Key Concepts")
                        st.write(
                            current_step_data.get('concepts',
                                                  'No concepts specified'))
                    # Theory section
                    if current_step_data.get('theory'):
                        st.subheader("Understand the Theory")
                        st.write(
                            current_step_data.get('theory',
                                                  'No theory specified'))

                    # Process section
                    if current_step_data.get('process'):
                        st.subheader("⚙️ Building Process")
                        st.write(
                            current_step_data.get(
                                'process', 'No process details available'))

                    # Code example section
                    if current_step_data.get('code_example'):
                        st.subheader("💻 Code Example")
                        st.code(current_step_data.get('code_example', ''),
                                language='python')

                    # Tips section
                    if current_step_data.get('tips'):
                        st.subheader("💡 Tips & Best Practices")
                        st.info(
                            current_step_data.get('tips', 'No tips available'))
            else:
                # Fallback for old format (plain text)
                st.write(current_step_data)

            # Step completion toggle
            col1, col2, col3 = st.columns([2, 1, 1])

            with col1:
                step_completed = st.checkbox(
                    "Mark this step as completed",
                    value=st.session_state.step_completed[current_step],
                    key=f"step_complete_{current_step}")
                if step_completed != st.session_state.step_completed[
                        current_step]:
                    st.session_state.step_completed[
                        current_step] = step_completed
                    st.rerun()

            with col2:
                if current_step > 0 and st.button("← Previous"):
                    st.session_state.current_step = current_step - 1
                    st.rerun()

            with col3:
                if current_step < total_steps - 1 and st.button("Next →"):
                    st.session_state.current_step = current_step + 1
                    st.rerun()

            # AI Assistant
            st.markdown("---")
            st.subheader("🤖 AI Assistant")
            st.write(
                "Ask questions, request code help, or get explanations for this step:"
            )

            user_question = st.text_area(
                "Your question:",
                placeholder=
                "e.g., How do I implement this feature? Can you show me an example?"
            )

            if st.button("Get AI Help",
                         use_container_width=True) and user_question:
                with st.spinner("Getting AI assistance..."):
                    project_context = f"Project: {project.get('name', '')} - {project.get('description', '')}"

                    # Handle both new detailed format and old text format
                    if isinstance(current_step_data, dict):
                        step_context = f"Current Step {current_step + 1}: {current_step_data.get('summary', 'No summary available')}"
                        if current_step_data.get('concepts'):
                            step_context += f"\nConcepts: {current_step_data.get('concepts')}"
                    else:
                        step_context = f"Current Step {current_step + 1}: {current_step_data}"

                    ai_response = get_ai_assistance(user_question,
                                                    project_context,
                                                    step_context)

                    st.markdown("### 💡 AI Response:")
                    st.write(ai_response)

        # Project completion check
        if all(st.session_state.step_completed):
            st.markdown("---")
            st.success("🎉 Congratulations! You've completed this project!")
            st.balloons()

            if st.button("Start New Project", use_container_width=True):
                st.session_state.selected_project = None
                st.session_state.project_steps = []
                st.session_state.current_step = 0
                st.session_state.step_completed = []
                st.session_state.selected_domain = ""
                st.session_state.projects = []
                st.rerun()

    else:
        st.error(
            "No steps available for this project. Please try selecting another project."
        )


def main():
    """Main application function"""
    st.set_page_config(page_title="ProjectAI Learning Platform",
                       page_icon="🚀",
                       layout="wide",
                       initial_sidebar_state="collapsed")

    # Custom CSS for minimalistic design
    st.markdown("""
    <style>
    .main > div {
        padding-top: 2rem;
    }
    .stButton > button {
        border-radius: 10px;
        border: 1px solid #e0e0e0;
        padding: 0.5rem 1rem;
        transition: all 0.3s;
    }
    .stButton > button:hover {
        border-color: #ff6b6b;
        color: #ff6b6b;
    }
    </style>
    """,
                unsafe_allow_html=True)

    # Initialize session state
    initialize_session_state()

    # Route to appropriate page
    if st.session_state.page == "landing":
        landing_page()
    elif st.session_state.page == "login":
        login_page()
    elif st.session_state.page == "signup":
        signup_page()
    elif st.session_state.page == "dashboard" and st.session_state.authenticated:
        dashboard()
    else:
        st.session_state.page = "landing"
        st.rerun()


if __name__ == "__main__":
    main()
