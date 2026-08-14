import streamlit as st
from google import genai
from google.genai import types

# ---------------------------------------------------------
# 1. การตั้งค่าหน้าตาของแอปพลิเคชัน
# ---------------------------------------------------------
st.set_page_config(
    page_title="Gemini 2.5 Assistant",
    page_icon="🤖",
    layout="centered"
)

st.title("🤖 My Personal AI Assistant")
st.caption("ขุมพลัง Gemini 2.5 Flash ผ่าน Google GenAI SDK เวอร์ชันใหม่")

# ---------------------------------------------------------
# 2. จัดการ API Key (รองรับ Streamlit Secrets และ Sidebar)
# ---------------------------------------------------------
api_key = None

if "GEMINI_API_KEY" in st.secrets:
    api_key = st.secrets["GEMINI_API_KEY"]
else:
    with st.sidebar:
        st.header("⚙️ ตั้งค่าระบบ")
        api_key = st.text_input("ใส่ Gemini API Key:", type="password")

if not api_key:
    st.info("กรุณากรอก Gemini API Key ในแถบด้านซ้ายเพื่อเริ่มใช้งาน", icon="🗝️")
    st.stop()

# ---------------------------------------------------------
# 3. เริ่มต้น Client
# ---------------------------------------------------------
try:
    client = genai.Client(api_key=api_key)
except Exception as e:
    st.error(f"ไม่สามารถเชื่อมต่อ SDK ได้: {e}")
    st.stop()

# ---------------------------------------------------------
# 4. บันทึกประวัติการคุย (Session State)
# ---------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.markdown("---")
    if st.button("🗑️ ล้างประวัติการคุย", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# แสดงประวัติการแชทเดิมที่มีอยู่ในระบบ
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ---------------------------------------------------------
# 5. รับคำถามและส่งประมวลผล (Streaming Mode)
# ---------------------------------------------------------
if user_input := st.chat_input("พิมพ์ข้อความเพื่อคุยกับ AI..."):
    # แสดงข้อความผู้ใช้
    with st.chat_message("user"):
        st.markdown(user_input)
    
    st.session_state.messages.append({"role": "user", "content": user_input})

    # แปลงโครงสร้างข้อความให้อยู่ในรูปแบบ SDK ใหม่
    api_contents = []
    for msg in st.session_state.messages:
        role_type = "user" if msg["role"] == "user" else "model"
        api_contents.append(
            types.Content(
                role=role_type,
                parts=[types.Part.from_text(text=msg["content"])]
            )
        )

    # ส่งคำสั่งไปยัง Gemini 2.5 Flash
    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        full_response = ""

        try:
            response_stream = client.models.generate_content_stream(
                model='gemini-2.5-flash',
                contents=api_contents
            )

            for chunk in response_stream:
                if chunk.text:
                    full_response += chunk.text
                    response_placeholder.markdown(full_response + "▌")

            response_placeholder.markdown(full_response)
            st.session_state.messages.append({"role": "assistant", "content": full_response})

        except Exception as e:
            st.error(f"เกิดข้อผิดพลาดในการประมวลผล: {e}")
