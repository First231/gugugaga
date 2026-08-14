import streamlit as st
from google import genai
from google.genai import types

# ---------------------------------------------------------
# 1. การตั้งค่าหน้าตาของแอป
# ---------------------------------------------------------
st.set_page_config(
    page_title="Gemini AI Assistant",
    page_icon="🤖",
    layout="centered"
)

st.title("🤖 My Personal AI Assistant")
st.caption("ระบบแชท AI เชื่อมต่อผ่าน Google GenAI SDK (Auto-Model Detection)")

# ---------------------------------------------------------
# 2. จัดการ API Key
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
# 3. เริ่มต้น Client และเลือกโมเดลที่ใช้งานได้จริงให้อัตโนมัติ
# ---------------------------------------------------------
try:
    client = genai.Client(api_key=api_key)
except Exception as e:
    st.error(f"ไม่สามารถเชื่อมต่อ SDK ได้: {e}")
    st.stop()

# ฟังก์ชันดึงชื่อโมเดล Flash ที่ใช้งานได้ในปัจจุบัน
@st.cache_resource
def get_active_model_name(_client):
    try:
        # ดึงรายชื่อโมเดลทั้งหมดที่ API Key มีสิทธิ์ใช้งาน
        available_models = [m.name for m in _client.models.list()]
        
        # ค้นหาโมเดลตระกูล flash ที่ใช้งานได้
        for model_name in available_models:
            clean_name = model_name.replace("models/", "")
            if "flash" in clean_name.lower():
                return clean_name
        
        # หากไม่พบ flash ให้ใช้โมเดลตัวแรกที่พบ
        if available_models:
            return available_models[0].replace("models/", "")
    except Exception:
        pass
    
    # ค่าเริ่มต้นสำรองกรณีดึงรายการไม่สำเร็จ
    return "gemini-1.5-flash"

# เรียกใช้ฟังก์ชันหาชื่อโมเดล
active_model = get_active_model_name(client)

# แสดงชื่อโมเดลที่กำลังใช้งานใน Sidebar
with st.sidebar:
    st.caption(f"🟢 Active Model: `{active_model}`")

# ---------------------------------------------------------
# 4. บันทึกประวัติการคุย
# ---------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    if st.button("🗑️ ล้างประวัติการคุย", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# แสดงประวัติการแชทเดิม
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ---------------------------------------------------------
# 5. รับคำถามและส่งประมวลผล
# ---------------------------------------------------------
if user_input := st.chat_input("พิมพ์ข้อความเพื่อคุยกับ AI..."):
    with st.chat_message("user"):
        st.markdown(user_input)
    
    st.session_state.messages.append({"role": "user", "content": user_input})

    api_contents = []
    for msg in st.session_state.messages:
        role_type = "user" if msg["role"] == "user" else "model"
        api_contents.append(
            types.Content(
                role=role_type,
                parts=[types.Part.from_text(text=msg["content"])]
            )
        )

    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        full_response = ""

        try:
            # ใช้ชื่อโมเดลที่ค้นหาได้โดยอัตโนมัติ
            response_stream = client.models.generate_content_stream(
                model=active_model,
                contents=api_contents
            )

            for chunk in response_stream:
                if chunk.text:
                    full_response += chunk.text
                    response_placeholder.markdown(full_response + "▌")

            response_placeholder.markdown(full_response)
            st.session_state.messages.append({"role": "assistant", "content": full_response})

        except Exception as e:
            st.error(f"เกิดข้อผิดพลาดในการประมวลผล ({active_model}): {e}")
