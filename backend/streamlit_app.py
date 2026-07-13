import streamlit as st
import requests
import uuid

API_URL = "http://127.0.0.1:8000/hr"

st.set_page_config(
    page_title="HR Assistant",
    page_icon="🤖",
    layout="wide"
)


st.markdown("""
<style>
    .chat-item {
        padding: 10px;
        margin: 5px 0;
        border-radius: 8px;
        cursor: pointer;
        transition: background-color 0.2s;
    }
    .chat-item:hover {
        background-color: #f0f0f0;
    }
    .chat-item.active {
        background-color: #e3f2fd;
    }
    .sidebar-title {
        font-size: 14px;
        color: #666;
        margin-bottom: 10px;
    }
    .new-chat-btn {
        width: 100%;
        padding: 12px;
        background-color: #10a37f;
        color: white;
        border: none;
        border-radius: 8px;
        cursor: pointer;
        font-size: 14px;
        margin-bottom: 20px;
    }
    /* Styles for screening questions */
    .question-container {
        border: 1px solid #e0e0e0;
        border-radius: 10px;
        padding: 15px;
        margin: 10px 0;
        background-color: #fafafa;
    }
    .question-header {
        font-weight: bold;
        color: #333;
        margin-bottom: 8px;
    }
    .question-meta {
        font-size: 12px;
        color: #666;
    }
    /* NEW: Styles for AI HR Copilot */
    .copilot-container {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 12px;
        padding: 20px;
        margin: 20px 0;
        color: white;
    }
    .copilot-title {
        font-size: 20px;
        font-weight: bold;
        margin-bottom: 5px;
    }
    .copilot-subtitle {
        font-size: 14px;
        opacity: 0.9;
        margin-bottom: 15px;
    }
    .ai-history-container {
        background-color: #f8f9fa;
        border-radius: 8px;
        padding: 15px;
        margin-top: 15px;
        max-height: 300px;
        overflow-y: auto;
    }
    .ai-history-item {
        padding: 10px;
        margin: 8px 0;
        border-radius: 8px;
    }
    .ai-history-hr {
        background-color: #e3f2fd;
        border-left: 3px solid #2196f3;
    }
    .ai-history-ai {
        background-color: #f3e5f5;
        border-left: 3px solid #9c27b0;
    }
    .suggestion-chip {
        display: inline-block;
        padding: 6px 12px;
        margin: 4px;
        background-color: #e8eaf6;
        border-radius: 16px;
        font-size: 13px;
        cursor: pointer;
        transition: background-color 0.2s;
    }
    .suggestion-chip:hover {
        background-color: #c5cae9;
    }
</style>
""", unsafe_allow_html=True)


# Initialize session state
if "chat_id" not in st.session_state:
    st.session_state.chat_id = None

if "messages" not in st.session_state:
    st.session_state.messages = []

if "jd_generated" not in st.session_state:
    st.session_state.jd_generated = False

if "job_saved" not in st.session_state:
    st.session_state.job_saved = False

if "chat_title" not in st.session_state:
    st.session_state.chat_title = "New Job"

if "chats_list" not in st.session_state:
    st.session_state.chats_list = []

# Session state for screening questions
if "job_id" not in st.session_state:
    st.session_state.job_id = None

if "questions" not in st.session_state:
    st.session_state.questions = []

if "editing_question_id" not in st.session_state:
    st.session_state.editing_question_id = None

if "loading" not in st.session_state:
    st.session_state.loading = False

# Session state for AI HR Copilot
if "assistant_prompt" not in st.session_state:
    st.session_state.assistant_prompt = ""

if "assistant_loading" not in st.session_state:
    st.session_state.assistant_loading = False

if "ai_history" not in st.session_state:
    st.session_state.ai_history = []

if "selected_suggestion" not in st.session_state:
    st.session_state.selected_suggestion = ""

# Session state for publish workflow
if "published" not in st.session_state:
    st.session_state.published = False

if "apply_link" not in st.session_state:
    st.session_state.apply_link = ""


def fetch_chats_list():
    """Fetch all chats from backend."""
    try:
        response = requests.get(f"{API_URL}/chats")
        if response.status_code == 200:
            st.session_state.chats_list = response.json().get("chats", [])
    except Exception as e:
        print(f"Error fetching chats: {e}")


def create_new_chat():
    """Create a new chat conversation."""
    try:
        response = requests.post(f"{API_URL}/new-chat")
        if response.status_code == 200:
            data = response.json()
            st.session_state.chat_id = data["chat_id"]
            st.session_state.messages = []
            st.session_state.jd_generated = False
            st.session_state.job_saved = False
            st.session_state.chat_title = "New Job"
            
            # Reset screening questions state
            st.session_state.job_id = None
            st.session_state.questions = []
            st.session_state.editing_question_id = None
            st.session_state.loading = False
            
            # Reset AI HR Copilot state
            st.session_state.assistant_prompt = ""
            st.session_state.assistant_loading = False
            st.session_state.ai_history = []
            st.session_state.selected_suggestion = ""
            
            # Reset publish state
            st.session_state.published = False
            st.session_state.apply_link = ""
            
            # Add welcome message
            welcome_message = """Hi 👋

I'm your HR Recruitment Assistant.

Tell me about the role you want to hire for.

**Example:**

Need AI Developer in Bangalore."""
            
            st.session_state.messages.append({
                "role": "assistant",
                "content": welcome_message
            })
            
            fetch_chats_list()
            return True
    except Exception as e:
        print(f"Error creating chat: {e}")
    return False


def load_chat(chat_id: str):
    """Load an existing chat conversation."""
    try:
        response = requests.get(f"{API_URL}/chat/{chat_id}")
        if response.status_code == 200:
            data = response.json()
            st.session_state.chat_id = chat_id
            st.session_state.chat_title = data.get("title", "New Job")
            st.session_state.jd_generated = data.get("jd_generated", False)
            draft = data.get("draft", {})
            st.session_state.job_saved = draft.get("job_saved", False)
            
            # Load job_id and questions if job was saved
            st.session_state.job_id = draft.get("job_id", None)
            st.session_state.editing_question_id = None
            st.session_state.loading = False
            
            # Reset AI HR Copilot state when loading a chat
            st.session_state.assistant_prompt = ""
            st.session_state.assistant_loading = False
            st.session_state.ai_history = []
            st.session_state.selected_suggestion = ""
            
            # Reset publish state when loading a chat
            st.session_state.published = False
            st.session_state.apply_link = ""
            
            # Fetch questions if job exists
            if st.session_state.job_id:
                fetch_questions(st.session_state.job_id)
            else:
                st.session_state.questions = []
            
            # Load messages
            messages = data.get("messages", [])
            st.session_state.messages = [
                {"role": msg["role"], "content": msg["content"]}
                for msg in messages
            ]
            
            # If no messages, add welcome message
            if not st.session_state.messages:
                welcome_message = """Hi 👋

I'm your HR Recruitment Assistant.

Tell me about the role you want to hire for.

**Example:**

Need AI Developer in Bangalore."""
                
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": welcome_message
                })
            
            return True
    except Exception as e:
        print(f"Error loading chat: {e}")
    return False


def delete_chat(chat_id: str):
    """Delete a chat conversation."""
    try:
        response = requests.delete(f"{API_URL}/chat/{chat_id}")
        if response.status_code == 200:
            fetch_chats_list()
            if st.session_state.chat_id == chat_id:
                create_new_chat()
            return True
    except Exception as e:
        print(f"Error deleting chat: {e}")
    return False


def save_job():
    """Save the job to Supabase and get screening questions."""
    if not st.session_state.chat_id:
        return False, "No active chat.", None
    
    try:
        response = requests.post(
            f"{API_URL}/save-job",
            json={"chat_id": st.session_state.chat_id},
            timeout=60
        )
        
        if response.status_code == 200:
            data = response.json()
            st.session_state.job_saved = True
            st.session_state.job_id = data.get("job_id")
            st.session_state.questions = data.get("questions", [])
            
            return True, "✅ Job submitted successfully.\n\nAI generated screening questions below.", data
        else:
            error = response.json().get("detail", "Unknown error")
            return False, f"❌ Error: {error}", None
            
    except requests.exceptions.Timeout:
        return False, "❌ Request timed out. Please try again.", None
    except requests.exceptions.RequestException as e:
        return False, f"❌ Connection error: {str(e)}", None
    except Exception as e:
        return False, f"❌ Error: {str(e)}", None


def publish_job(job_id):
    """Publish a job and get the apply link."""
    try:
        response = requests.post(
            f"{API_URL}/jobs/{job_id}/publish",
            timeout=30
        )

        if response.status_code == 200:
            return True, response.json()

        return False, response.json()

    except Exception as e:
        return False, str(e)


# API helper functions for screening questions

def fetch_questions(job_id: str):
    """Fetch questions for a job from the backend."""
    try:
        response = requests.get(f"{API_URL}/questions/{job_id}", timeout=30)
        if response.status_code == 200:
            st.session_state.questions = response.json() if isinstance(response.json(), list) else response.json().get("questions", [])
            return True
        else:
            st.error(f"Failed to fetch questions: {response.status_code}")
            return False
    except requests.exceptions.Timeout:
        st.error("Request timed out while fetching questions.")
        return False
    except requests.exceptions.RequestException as e:
        st.error(f"Connection error: {str(e)}")
        return False
    except Exception as e:
        st.error(f"Error fetching questions: {str(e)}")
        return False


def update_question(question_id: str, new_question_text: str):
    """Update a question via API."""
    try:
        response = requests.put(
            f"{API_URL}/questions/{question_id}",
            json={"question": new_question_text},
            timeout=30
        )
        if response.status_code == 200:
            return True, "Question updated successfully."
        else:
            error = response.json().get("detail", "Unknown error")
            return False, f"Failed to update: {error}"
    except requests.exceptions.Timeout:
        return False, "Request timed out."
    except requests.exceptions.RequestException as e:
        return False, f"Connection error: {str(e)}"
    except Exception as e:
        return False, f"Error: {str(e)}"


def delete_question(question_id: str):
    """Delete a question via API."""
    try:
        response = requests.delete(
            f"{API_URL}/questions/{question_id}",
            timeout=30
        )
        if response.status_code == 200:
            return True, "Question deleted successfully."
        else:
            error = response.json().get("detail", "Unknown error")
            return False, f"Failed to delete: {error}"
    except requests.exceptions.Timeout:
        return False, "Request timed out."
    except requests.exceptions.RequestException as e:
        return False, f"Connection error: {str(e)}"
    except Exception as e:
        return False, f"Error: {str(e)}"


def add_question(job_id: str, question_text: str, question_type: str):
    """Add a new question via API."""
    try:
        response = requests.post(
            f"{API_URL}/questions",
            json={
                "job_id": job_id,
                "question": question_text,
                "question_type": question_type
            },
            timeout=30
        )
        if response.status_code == 200:
            return True, "Question added successfully.", response.json()
        else:
            error = response.json().get("detail", "Unknown error")
            return False, f"Failed to add: {error}", None
    except requests.exceptions.Timeout:
        return False, "Request timed out.", None
    except requests.exceptions.RequestException as e:
        return False, f"Connection error: {str(e)}", None
    except Exception as e:
        return False, f"Error: {str(e)}", None


def reorder_questions(job_id: str, question_ids: list):
    """Reorder questions via API."""
    try:
        response = requests.patch(
            f"{API_URL}/questions/reorder",
            json={
                "job_id": job_id,
                "question_ids": question_ids
            },
            timeout=30
        )
        if response.status_code == 200:
            return True, "Questions reordered successfully."
        else:
            error = response.json().get("detail", "Unknown error")
            return False, f"Failed to reorder: {error}"
    except requests.exceptions.Timeout:
        return False, "Request timed out."
    except requests.exceptions.RequestException as e:
        return False, f"Connection error: {str(e)}"
    except Exception as e:
        return False, f"Error: {str(e)}"


def move_question(index: int, direction: str):
    """Move a question up or down in the list."""
    questions = st.session_state.questions
    
    if direction == "up" and index > 0:
        questions[index], questions[index - 1] = questions[index - 1], questions[index]
    elif direction == "down" and index < len(questions) - 1:
        questions[index], questions[index + 1] = questions[index + 1], questions[index]
    else:
        return False
    
    question_ids = [q["id"] for q in questions]
    success, message = reorder_questions(st.session_state.job_id, question_ids)
    
    if success:
        st.session_state.questions = questions
        return True
    else:
        st.error(message)
        fetch_questions(st.session_state.job_id)
        return False


# AI HR Copilot API function

def call_ai_assistant(job_id: str, prompt: str):
    """Call the AI HR Copilot API to modify screening questions."""
    try:
        response = requests.post(
            f"{API_URL}/questions/assistant",
            json={
                "job_id": job_id,
                "prompt": prompt
            },
            timeout=60
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get("success"):
                return True, data.get("questions", []), data.get("operations", [])
            else:
                return False, None, data.get("message", "AI request failed.")
        else:
            error = response.json().get("detail", "Unknown error")
            return False, None, f"API error: {error}"
            
    except requests.exceptions.Timeout:
        return False, None, "Request timed out. Please try again."
    except requests.exceptions.RequestException as e:
        return False, None, f"Connection error: {str(e)}"
    except Exception as e:
        return False, None, f"Error: {str(e)}"


def generate_ai_response_message(operations: list, prompt: str):
    """Generate a human-readable response message from AI operations."""
    if not operations:
        return "Questions updated successfully."
    
    # Create a summary based on operations
    op_summaries = []
    for op in operations:
        op_type = op.get("type", "").lower()
        if op_type == "add":
            op_summaries.append("Added new question(s)")
        elif op_type == "update":
            op_summaries.append("Updated question(s)")
        elif op_type == "delete":
            op_summaries.append("Deleted question(s)")
        elif op_type == "reorder":
            op_summaries.append("Reordered questions")
    
    if op_summaries:
        return ". ".join(list(set(op_summaries))) + "."
    
    return "Questions updated successfully."


# AI HR Copilot UI Component

def render_ai_hr_copilot():
    """Render the AI HR Copilot interface."""
    
    st.markdown("---")
    
    # Copilot header with gradient background
    st.markdown("""
    <div class="copilot-container">
        <div class="copilot-title">🤖 AI HR Copilot</div>
        <div class="copilot-subtitle">Ask the AI to modify screening questions using natural language.</div>
    </div>
    """, unsafe_allow_html=True)
    
    
    placeholder_text = """Examples:

• Change question 2 to "What is your current CTC?"
• Add one behavioural question
• Remove duplicate questions
• Make questions suitable for freshers
• Generate two coding questions
• Replace Java with Python"""
    
    # Use selected suggestion if available
    default_value = st.session_state.selected_suggestion if st.session_state.selected_suggestion else ""
    
    assistant_prompt = st.text_area(
        "Ask the AI",
        value=default_value,
        placeholder=placeholder_text,
        height=120,
        key="ai_prompt_input",
        disabled=st.session_state.assistant_loading
    )
    
    # Clear the selected suggestion after it's been used
    if st.session_state.selected_suggestion:
        st.session_state.selected_suggestion = ""
    
    # Ask AI button
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col2:
        button_disabled = st.session_state.assistant_loading or not assistant_prompt.strip()
        
        if st.button(
            "🚀 Ask AI" if not st.session_state.assistant_loading else "⏳ Processing...",
            key="ask_ai_button",
            type="primary",
            use_container_width=True,
            disabled=button_disabled
        ):
            if assistant_prompt.strip():
                st.session_state.assistant_loading = True
                st.session_state.assistant_prompt = assistant_prompt.strip()
                st.rerun()
    
    # Process AI request if loading
    if st.session_state.assistant_loading and st.session_state.assistant_prompt:
        with st.spinner("🤔 Thinking...\n\nUpdating screening questions..."):
            success, updated_questions, result = call_ai_assistant(
                st.session_state.job_id,
                st.session_state.assistant_prompt
            )
        
        if success:
            # Update questions in session state
            st.session_state.questions = updated_questions
            
            # Generate response message
            if isinstance(result, list):
                ai_response = generate_ai_response_message(result, st.session_state.assistant_prompt)
            else:
                ai_response = "Questions updated successfully."
            
            # Add to conversation history
            st.session_state.ai_history.append({
                "role": "hr",
                "content": st.session_state.assistant_prompt
            })
            st.session_state.ai_history.append({
                "role": "ai",
                "content": ai_response
            })
            
            st.success(f"✅ {ai_response}")
        else:
            error_message = result if isinstance(result, str) else "Failed to update questions."
            st.error(f"❌ {error_message}")
            
            # Add error to history
            st.session_state.ai_history.append({
                "role": "hr",
                "content": st.session_state.assistant_prompt
            })
            st.session_state.ai_history.append({
                "role": "ai",
                "content": f"Error: {error_message}"
            })
        
        # Reset loading state
        st.session_state.assistant_loading = False
        st.session_state.assistant_prompt = ""
        st.rerun()
    
    # Display conversation history
    if st.session_state.ai_history:
        st.markdown("---")
        st.markdown("**📝 Conversation History**")
    
        # Use a container with custom styling
        history_container = st.container()
    
        with history_container:
            for idx, entry in enumerate(st.session_state.ai_history):
                role = entry.get("role", "")
                content = entry.get("content", "")
            
                if role == "hr":
                    st.markdown(
                        f"""
                    <div style="
                        background-color: #e3f2fd;
                        border-left: 4px solid #2196f3;
                        padding: 12px 15px;
                        margin: 8px 0;
                        border-radius: 8px;
                        color: #1a1a1a;
                    ">
                        <strong>👤 HR:</strong> {content}
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                elif role == "ai":
                    st.markdown(
                    f"""
                    <div style="
                        background-color: #f3e5f5;
                        border-left: 4px solid #9c27b0;
                        padding: 12px 15px;
                        margin: 8px 0;
                        border-radius: 8px;
                        color: #1a1a1a;
                    ">
                        <strong>🤖 AI:</strong> {content}
                    </div>
                    """,
                    unsafe_allow_html=True
                )
    
        # Clear history button
        if st.button("🗑️ Clear History", key="clear_ai_history"):
            st.session_state.ai_history = []
            st.rerun()


# UI component for displaying screening questions

def render_screening_questions():
    """Render the screening questions management UI."""
    
    st.markdown("---")
    st.subheader("🎯 AI Generated Screening Questions")
    
    questions = st.session_state.questions
    
    if not questions:
        st.info("No screening questions available.")
    else:
        # Display each question
        for idx, question in enumerate(questions):
            question_id = question.get("id")
            question_text = question.get("question", "")
            question_type = question.get("question_type", "general")
            is_required = question.get("required", False)
            
            # Check if this question is being edited
            is_editing = st.session_state.editing_question_id == question_id
            
            with st.container():
                st.markdown(f"""
                <div class="question-container">
                    <div class="question-header">Question {idx + 1}</div>
                </div>
                """, unsafe_allow_html=True)
                
                if is_editing:
                    render_question_edit_mode(question_id, question_text, idx)
                else:
                    render_question_display_mode(question_id, question_text, question_type, is_required, idx)
                
                st.markdown("")
    
    # Add new question form (collapsible)
    with st.expander("➕ Add Question Manually"):
        render_add_question_form()
    
    # Render AI HR Copilot below the questions
    render_ai_hr_copilot()


def render_question_display_mode(question_id: str, question_text: str, question_type: str, is_required: bool, idx: int):
    """Render a question in display mode."""
    
    st.markdown(f"**{question_text}**")
    
    col_type, col_required, col_spacer = st.columns([1, 1, 2])
    
    with col_type:
        st.markdown(f"**Type:** {question_type.capitalize()}")
    
    with col_required:
        required_text = "Yes" if is_required else "No"
        st.markdown(f"**Required:** {required_text}")
    
    col_edit, col_delete, col_up, col_down, col_spacer2 = st.columns([1, 1, 0.5, 0.5, 2])
    
    with col_edit:
        if st.button("✏️ Edit", key=f"edit_{question_id}"):
            st.session_state.editing_question_id = question_id
            st.rerun()
    
    with col_delete:
        if st.button("🗑️ Delete", key=f"delete_{question_id}"):
            success, message = delete_question(question_id)
            if success:
                st.session_state.questions = [
                    q for q in st.session_state.questions if q["id"] != question_id
                ]
                st.success("Question deleted.")
                st.rerun()
            else:
                st.error(message)
    
    with col_up:
        disabled_up = idx == 0
        if st.button("⬆️", key=f"up_{question_id}", disabled=disabled_up):
            if move_question(idx, "up"):
                st.rerun()
    
    with col_down:
        disabled_down = idx == len(st.session_state.questions) - 1
        if st.button("⬇️", key=f"down_{question_id}", disabled=disabled_down):
            if move_question(idx, "down"):
                st.rerun()


def render_question_edit_mode(question_id: str, question_text: str, idx: int):
    """Render a question in edit mode."""
    
    edited_text = st.text_area(
        "Edit Question",
        value=question_text,
        key=f"edit_text_{question_id}",
        height=100
    )
    
    col_save, col_cancel, col_spacer = st.columns([1, 1, 3])
    
    with col_save:
        if st.button("💾 Save", key=f"save_{question_id}", type="primary"):
            if edited_text.strip():
                success, message = update_question(question_id, edited_text.strip())
                if success:
                    for q in st.session_state.questions:
                        if q["id"] == question_id:
                            q["question"] = edited_text.strip()
                            break
                    st.session_state.editing_question_id = None
                    st.success("Question updated.")
                    st.rerun()
                else:
                    st.error(message)
            else:
                st.warning("Question text cannot be empty.")
    
    with col_cancel:
        if st.button("❌ Cancel", key=f"cancel_{question_id}"):
            st.session_state.editing_question_id = None
            st.rerun()


def render_add_question_form():
    """Render the form to add a new question."""
    
    with st.form(key="add_question_form", clear_on_submit=True):
        new_question_text = st.text_area(
            "Question Text",
            placeholder="Enter your screening question here...",
            height=80
        )
        
        question_type = st.selectbox(
            "Question Type",
            options=["technical", "experience", "behavioral", "hr"],
            format_func=lambda x: x.capitalize()
        )
        
        submitted = st.form_submit_button("Add Question", type="primary")
        
        if submitted:
            if new_question_text.strip():
                success, message, new_question = add_question(
                    st.session_state.job_id,
                    new_question_text.strip(),
                    question_type
                )
                if success:
                    fetch_questions(st.session_state.job_id)
                    st.success("Question added successfully!")
                    st.rerun()
                else:
                    st.error(message)
            else:
                st.warning("Please enter a question.")


# Fetch chats list on load
fetch_chats_list()

# Initialize with a new chat if none exists
if not st.session_state.chat_id:
    create_new_chat()


# Sidebar
with st.sidebar:
    st.title("🤖 HR Assistant")
    
    st.markdown("---")
    
    if st.button("➕ New Chat", use_container_width=True, type="primary"):
        create_new_chat()
        st.rerun()
    
    st.markdown("---")
    
    st.markdown("**Recent Conversations**")
    
    for chat in st.session_state.chats_list:
        chat_id = chat["chat_id"]
        title = chat.get("title", "New Job")
        is_active = chat_id == st.session_state.chat_id
        
        col1, col2 = st.columns([4, 1])
        
        with col1:
            button_type = "primary" if is_active else "secondary"
            if st.button(
                f"💼 {title[:25]}..." if len(title) > 25 else f"💼 {title}",
                key=f"chat_{chat_id}",
                use_container_width=True,
                type=button_type
            ):
                if not is_active:
                    load_chat(chat_id)
                    st.rerun()
        
        with col2:
            if st.button("🗑️", key=f"delete_{chat_id}"):
                delete_chat(chat_id)
                st.rerun()
    
    st.markdown("---")


# Main chat area
st.title("💼 HR AI Assistant")

if st.session_state.chat_title != "New Job":
    st.caption(f"📝 {st.session_state.chat_title}")

# Display chat messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Show Submit Job button if JD is generated and not yet saved
if st.session_state.jd_generated and not st.session_state.job_saved:
    
    st.markdown("---")
    
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col2:
        submit_disabled = st.session_state.loading
        
        if st.button(
            "📤 Submit Job",
            use_container_width=True,
            type="primary",
            disabled=submit_disabled
        ):
            st.session_state.loading = True
            
            with st.spinner("Generating Screening Questions..."):
                success, message, data = save_job()
            
            st.session_state.loading = False
            
            st.session_state.messages.append({
                "role": "assistant",
                "content": message
            })
            
            fetch_chats_list()
            st.rerun()

# Show success message and screening questions after saving
if st.session_state.job_saved:

    st.markdown("---")
    st.success("✅ Job Submitted Successfully!")
    
    # Display screening questions management UI (includes AI HR Copilot)
    render_screening_questions()
    
    # ============================================================
    # PUBLISH JOB SECTION
    # ============================================================
    st.markdown("---")
    
    # Show publish UI only if not yet published
    if not st.session_state.published:
        
        st.subheader("🚀 Publish Job")
        
        st.info("Once published, candidates can apply using the generated link.")
        
        if st.button(
            "Publish Job",
            type="primary",
            use_container_width=True
        ):
            with st.spinner("Publishing Job..."):
                success, data = publish_job(st.session_state.job_id)

            if success:
                st.session_state.published = True
                st.session_state.apply_link = data.get("apply_link", "")
                st.rerun()
            else:
                error_msg = data.get("detail", str(data)) if isinstance(data, dict) else str(data)
                st.error(f"❌ Failed to publish: {error_msg}")
    
    # Show publish success card
    if st.session_state.published:
        
        st.markdown("""
        <div style="
            border: 2px solid #4CAF50;
            border-radius: 12px;
            padding: 25px;
            background: linear-gradient(135deg, #e8f5e9 0%, #c8e6c9 100%);
            margin: 20px 0;
        ">
            <h3 style="color: #2e7d32; margin-bottom: 15px; text-align: center;">
                🎉 Job Published Successfully!
            </h3>
            <div style="
                display: flex;
                align-items: center;
                justify-content: center;
                margin-bottom: 15px;
            ">
                <span style="
                    background-color: #4CAF50;
                    color: white;
                    padding: 5px 15px;
                    border-radius: 20px;
                    font-weight: bold;
                ">🟢 Published</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("**📋 Application Link**")
        st.code(st.session_state.apply_link)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown(
                f'<a href="{st.session_state.apply_link}" target="_blank">'
                f'<button style="width: 100%; padding: 10px; background-color: #2196F3; '
                f'color: white; border: none; border-radius: 8px; cursor: pointer; '
                f'font-size: 14px;">🔗 Open Apply Link</button></a>',
                unsafe_allow_html=True
            )
        
        with col2:
            if st.button("📋 Copy Link", use_container_width=True):
                st.write(f"Link copied: {st.session_state.apply_link}")
                st.toast("Link copied to clipboard!", icon="✅")
    
    st.markdown("---")

    col1, col2, col3 = st.columns([1, 1, 1])

    with col2:
        if st.button(
            "➕ Create Another Job",
            use_container_width=True
        ):
            create_new_chat()
            st.rerun()

# Chat input
if not st.session_state.job_saved:
    prompt = st.chat_input("Type your message...")
    
    if prompt:
        st.session_state.messages.append({
            "role": "user",
            "content": prompt
        })
        
        with st.chat_message("user"):
            st.markdown(prompt)
        
        try:
            with st.spinner("Thinking..."):
                response = requests.post(
                    f"{API_URL}/chat",
                    json={
                        "chat_id": st.session_state.chat_id,
                        "message": prompt
                    }
                )
                
                data = response.json()
                reply = data.get("reply", "")
                jd_generated = data.get("jd_generated", False)
                title = data.get("title", "New Job")
                
                st.session_state.jd_generated = jd_generated
                st.session_state.chat_title = title
        
        except Exception as e:
            reply = f"❌ Error: {str(e)}"
        
        st.session_state.messages.append({
            "role": "assistant",
            "content": reply
        })
        
        fetch_chats_list()
        st.rerun()
