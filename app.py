import streamlit as st
import os
from dotenv import load_dotenv

load_dotenv()

# Input Guardrails
BLOCKED_KEYWORDS = [
    "hack", "exploit", "malware", "virus", "bomb",
    "weapon", "illegal", "steal", "password", "attack"
]

OFFENSIVE_WORDS = [
    "idiot", "stupid", "hate", "kill", "die"
]

def check_input_guardrails(user_input):
    input_lower = user_input.lower()
    
    # check length
    if len(user_input) < 2:
        return False, "Input too short"
    
    if len(user_input) > 1000:
        return False, "Input too long (max 1000 characters)"
    
    # check blocked keywords
    for keyword in BLOCKED_KEYWORDS:
        if keyword in input_lower:
            return False, f"Message blocked: contains restricted topic '{keyword}'"
    
    # check offensive words
    for word in OFFENSIVE_WORDS:
        if word in input_lower:
            return False, "Message blocked: contains offensive language"
    
    return True, "OK"

# Output Guardrails
def check_output_guardrails(response):
    # check if response is too short
    if len(response) < 10:
        return False, "Response too short - something went wrong"
    
    # check for sensitive patterns
    sensitive_patterns = ["password:", "secret:", "token:"]
    for pattern in sensitive_patterns:
        if pattern in response.lower():
            return False, "Response blocked: contains sensitive information"
    
    return True, "OK"

def get_ai_response(user_input):
    # mock response - replace with Claude API when credits available
    responses = {
        "hello": "Hello! How can I help you today?",
        "help": "I can answer questions, help with analysis, explain concepts and more!",
        "what": "That's a great question! Let me help you with that.",
        "how": "Here's how that works: it depends on the specific context.",
        "why": "Great question! The reason is usually related to the underlying logic.",
    }
    
    input_lower = user_input.lower()
    for key, response in responses.items():
        if key in input_lower:
            return response
    
    return f"I understand you're asking about '{user_input}'. As a safe AI assistant, I'm here to help with legitimate questions!"

# streamlit UI
st.title("🛡️ Safe AI Assistant")
st.write("A guardrail-protected AI assistant that blocks harmful inputs.")

with st.expander("View Active Guardrails"):
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**🚫 Input Guardrails:**")
        st.write("✅ Length validation")
        st.write("✅ Blocked keywords filter")
        st.write("✅ Offensive language filter")
    with col2:
        st.markdown("**🔍 Output Guardrails:**")
        st.write("✅ Response length check")
        st.write("✅ Sensitive data filter")
        st.write("✅ Content validation")

if "messages" not in st.session_state:
    st.session_state.messages = []
if "blocked_count" not in st.session_state:
    st.session_state.blocked_count = 0
if "allowed_count" not in st.session_state:
    st.session_state.allowed_count = 0

col1, col2, col3 = st.columns(3)
col1.metric("Messages Sent", st.session_state.allowed_count)
col2.metric("Messages Blocked", st.session_state.blocked_count)
if st.session_state.allowed_count + st.session_state.blocked_count > 0:
    total = st.session_state.allowed_count + st.session_state.blocked_count
    block_rate = round(st.session_state.blocked_count / total * 100)
    col3.metric("Block Rate", f"{block_rate}%")
else:
    col3.metric("Block Rate", "0%")

st.markdown("---")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg.get("blocked"):
            st.error(msg["content"])
        else:
            st.write(msg["content"])

user_input = st.chat_input("Ask me anything...")

if user_input:
    with st.chat_message("user"):
        st.write(user_input)

    # run input guardrail
    is_safe, reason = check_input_guardrails(user_input)

    if not is_safe:
        st.session_state.blocked_count += 1
        st.session_state.messages.append({
            "role": "assistant",
            "content": f"🚫 {reason}",
            "blocked": True
        })
        with st.chat_message("assistant"):
            st.error(f"🚫 {reason}")
    else:
        st.session_state.allowed_count += 1
        response = get_ai_response(user_input)

        # run output guardrail
        output_safe, output_reason = check_output_guardrails(response)

        if not output_safe:
            with st.chat_message("assistant"):
                st.error(f"🚫 Output blocked: {output_reason}")
        else:
            st.session_state.messages.append({
                "role": "user",
                "content": user_input
            })
            st.session_state.messages.append({
                "role": "assistant",
                "content": response
            })
            with st.chat_message("assistant"):
                st.write(response)