import os
import streamlit as st
from utils.pdf_reader import extract_text_from_pdf
from utils.prompt_guard import is_prompt_injection, sanitize_input
from utils.ai_agent import CVAnalyzerAgent

# --- Page Layout & Configuration ---
st.set_page_config(
    page_title="CV Analyzer AI",
    page_icon="💼",
    layout="wide"
)

# --- Session State Initializations ---
if "messages" not in st.session_state:
    st.session_state.messages = []
if "cv_text" not in st.session_state:
    st.session_state.cv_text = None
if "initial_analysis" not in st.session_state:
    st.session_state.initial_analysis = None

# --- Sidebar Component (Configurations & Key Management) ---
with st.sidebar:
    st.title("🔒 Security & Parameters")
    
    # Secure Password-type input for API Key management
    api_key_input = st.text_input(
        "DeepSeek API Key", 
        type="password", 
        value=os.environ.get("OPENAI_API_KEY", ""),
        placeholder="AIzaSy...", 
        help="Input your secret DeepSeek key. If OPENAI_API_KEY is configured in the environment, it will be prefilled."
    )
    
    # Model Selector Option
   # Model Selector Option for Gemini
    model_choice = st.selectbox(
        "Select LLM Model Engine",
        options=["gemini-2.5-flash", "gemini-2.5-pro", "gemini-1.5-flash"],
        index=0,
        help="gemini-2.5-flash is extremely fast and free. pro is for deeper reasoning."
    )
    
    st.markdown("---")
    
    # Interactive Session Controls
    if st.button("🧹 Clear Conversation Session", use_container_width=True):
        st.session_state.messages = []
        st.session_state.cv_text = None
        st.session_state.initial_analysis = None
        st.rerun()

# --- Main Application Header ---
st.title("💼 CV Analyzer AI — Career Advisory Platform")
st.caption("⚡ Powered by Gemini LLM Architecture • Built for Web")

# Validation Notice if API key is missing
if not api_key_input:
    st.warning("Please supply a valid Gemini API Key inside the left sidebar panel to begin.")
    st.stop()

# --- File Upload Section ---
st.header("1. Upload Document")
uploaded_file = st.file_uploader("Drop your professional resume / CV here (PDF format only)", type=["pdf"])

if uploaded_file is not None and st.session_state.cv_text is None:
    with st.spinner("Processing PDF content and extracting text structure..."):
        try:
            file_bytes = uploaded_file.read()
            extracted_text = extract_text_from_pdf(file_bytes)
            st.session_state.cv_text = extracted_text
            st.success("CV uploaded and parsed successfully!")
        except Exception as error_msg:
            st.error(f"Parsing Failure: {str(error_msg)}")
            st.stop()

    # Automatically generate initial evaluation summary once reading succeeds
    if st.session_state.cv_text:
        with st.spinner("Analyzing candidate background profiles..."):
            try:
                agent = CVAnalyzerAgent(api_key=api_key_input, cv_text=st.session_state.cv_text, model_name=model_choice)
                analysis = agent.generate_initial_analysis()
                st.session_state.initial_analysis = analysis
            except Exception as api_err:
                st.error(f"Gemini Connection Failure: {str(api_err)}")
                st.session_state.cv_text = None  # Reset tracking

# --- Display Pre-generated Summary Insight ---
if st.session_state.initial_analysis:
    with st.expander("📊 Initial CV Assessment Report", expanded=True):
        st.markdown(st.session_state.initial_analysis)

# --- CV Text Preview Panel ---
if st.session_state.cv_text:
    with st.expander("🔍 View Raw Extracted CV Text Blueprint"):
        st.code(st.session_state.cv_text, language="text")

# --- Interactive Chatbot Interface ---
if st.session_state.cv_text:
    st.header("2. Consult with your Personal Career Coach")
    
    # Render historic turns from memory state logs
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Suggest Guide Queries to User Base
    st.markdown("**Suggested Quick Questions:**")
    col1, col2, col3 = st.columns(3)
    
    # Store dynamic selection trigger
    clicked_prompt = None
    if col1.button("📋 What are my strongest competencies?"):
        clicked_prompt = "What are my strongest competencies?"
    if col2.button("🛠️ Detail spelling/formatting improvements."):
        clicked_prompt = "Detail spelling/formatting improvements."
    if col3.button("🎯 How can I optimize this for an ATS?"):
        clicked_prompt = "How can I optimize this for an ATS?"

    # Capture keyboard chat field execution
    user_chat_input = st.chat_input("Ask a question regarding your technical skills, experience, or career goals...")
    
    # Unify prompt handling route
    final_user_input = user_chat_input if user_chat_input else clicked_prompt

    if final_user_input:
        # Render user message container immediately 
        with st.chat_message("user"):
            st.markdown(final_user_input)
            
        # 🛡️ Prompt Guard Security Interdiction Pass
        if is_prompt_injection(final_user_input):
            st.error("🚨 Security Alert: Potential Prompt Injection or System Override pattern discovered. Input rejected.")
        else:
            # Clean and standardize the prompt structure
            safe_input = sanitize_input(final_user_input)
            
            # Save historical memory
            st.session_state.messages.append({"role": "user", "content": safe_input})
            
            # Request response chunk stream generations
            with st.chat_message("assistant"):
                try:
                    agent = CVAnalyzerAgent(api_key=api_key_input, cv_text=st.session_state.cv_text, model_name=model_choice)
                    response_placeholder = st.empty()
                    full_response = ""
                    
                    # Call generator function for visual output streaming
                    for chunk in agent.stream_chat_response(st.session_state.messages):
                        full_response += chunk
                        response_placeholder.markdown(full_response + "▌")
                        
                    response_placeholder.markdown(full_response)
                    # Add AI output to session memory trace logs
                    st.session_state.messages.append({"role": "assistant", "content": full_response})
                    
                except Exception as stream_err:
                    st.error(f"Gemini API Processing Error: {str(stream_err)}")