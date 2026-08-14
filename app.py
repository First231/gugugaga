import streamlit as st
from google import genai
from google.genai import types

# ---------------------------------------------------------
# 1. การตั้งค่าหน้าตาของแอปพลิเคชัน (Page Configuration)
# ---------------------------------------------------------
st.set_page_config(
    page_title="Gemini AI Assistant",
    page_icon="🤖",
    layout="centered"
)

st.title("🤖 My Personal AI Assistant")
st.caption("อัปเดตระบบด้วย Google GenAI SDK เวอร์ชันใหม่ รองรับ Streaming และบันทึกประวัติการคุย")

# ---------------------------------------------------------
# 2. จัดการ API Key (รองรับทั้ง Streamlit Secrets และการกรอกผ่าน UI)
# ---------------------------------------------------------
api_key = None

# ตรวจสอบว่ามีการตั้งค่า Secrets หลังบ้านไว้หรือไม่
if "GEMINI_API_KEY" in st.secrets:
    api_key = st.secrets["GEMINI_API_KEY"]
else:
    # หากไม่มีใน Secrets จะแสดงช่องให้กรอก API Key ที่ Sidebar
    with st.sidebar:
        st.header("⚙️ ตั้งค่าระบบ")
        api_key = st.text_input("ใส่ Gemini API Key:", type="password", help="ขอรับ API Key ได้ฟรีที่ Google AI Studio")
        st.markdown("---")
        st.markdown("[👉 ขอ API Key ฟรีที่นี่](https://aistudio.google.com/)")

if not api_key:
    st.info("👋 ยินดีต้อนรับ! กรุณากรอก Gemini API Key ในแถบด้านซ้ายเพื่อเริ่มใช้งาน", icon="🗝️")
    st.stop()

# ---------------------------------------------------------
# 3. เริ่มต้นสร้าง Client จาก Google GenAI SDK
# ---------------------------------------------------------
try:
    client = genai.Client(api_key=api_key)
except Exception as e:
    st.error(f"ไม่สามารถเชื่อมต่อกับ Google GenAI SDK ได้: {e}")
    st.stop()

# ---------------------------------------------------------
# 4. จัดการประวัติการคุย (Session State)
# ---------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

# ปุ่มล้างประวัติการแชทใน Sidebar
with st.sidebar:
    if st.button("🗑️ ล้างประวัติการคุย", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# แสดงประวัติการแชทเดิมที่มีอยู่ในระบบ
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ---------------------------------------------------------
# 5. การรับคำถามและประมวลผลคำตอบ (Streaming Processing)
# ---------------------------------------------------------
if user_input := st.chat_input("พิมพ์ข้อความเพื่อคุยกับ AI..."):
    # แสดงข้อความฝั่งผู้ใช้ทันที
    with st.chat_message("user"):
        st.markdown(user_input)
    
    # บันทึกคำถามผู้ใช้ลงในประวัติ
    st.session_state.messages.append({"role": "user", "content": user_input})

    # แปลงประวัติการคุยเป็นรูปแบบ Content Types ของ SDK ใหม่
    api_contents = []
    for msg in st.session_state.messages:
        # กำหนด Role: 'user' หรือ 'model' (ตามข้อกำหนดของ Gemini API)
        role_type = "user" if msg["role"] == "user" else "model"
        api_contents.append(
            types.Content(
                role=role_type,
                parts=[types.Part.from_text(text=msg["content"])]
            )
        )

    # ส่งคำสั่งไปยังโมเดลและแสดงผลคำตอบแบบ Streaming
    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        full_response = ""

        try:
            # เรียกใช้โมเดลรุ่นใหม่ล่าสุดผ่าน client.models.generate_content_stream
            response_stream = client.models.generate_content_stream(
                model='gemini-2.0-flash',
                contents=api_contents
            )

            # ค่อยๆ ดึงข้อความทีละส่วนมาต่อกันแบบ Streaming
            for chunk in response_stream:
                if chunk.text:
                    full_response += chunk.text
                    response_placeholder.markdown(full_response + "▌")

            # แสดงผลข้อความฉบับสมบูรณ์เมื่อประมวลผลเสร็จสิ้น
            response_placeholder.markdown(full_response)
            
            # บันทึกคำตอบของ AI ลงในประวัติการคุย
            st.session_state.messages.append({"role": "assistant", "content": full_response})

        except Exception as e:
            st.error(f"เกิดข้อผิดพลาดในการประมวลผล: {e}")
