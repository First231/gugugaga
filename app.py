import streamlit as st
from google import genai
from google.genai import types

# 1. ตั้งค่าหน้าตาของ Web App
st.set_page_config(page_title="My AI Assistant", page_icon="🤖", layout="centered")
st.title("🤖 My Personal AI Assistant")
st.caption("Web App AI รองรับการจำประวัติการคุย คล้าย Gemini / ChatGPT")

# 2. ตรวจสอบการใส่ API Key (ดึงจาก Environment Variable เพื่อความปลอดภัย)
# แนะนำให้ขอฟรีจาก Google AI Studio
api_key = st.sidebar.text_input("AIzaSyAru9DCoS7y4K-aNqZf_LNTnbgwHsiXs5M", type="password")

if not api_key:
    st.info("กรุณาใส่ API Key ที่แถบด้านซ้ายเพื่อเริ่มต้นใช้งาน", icon="🗝️")
else:
    # เริ่มต้นเชื่อมต่อกับระบบของ Google GenAI
    client = genai.Client(api_key=api_key)

    # 3. จัดการระบบบันทึกประวัติการคุย (Chat History) ด้วย Session State
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # 4. แสดงผลประวัติการคุยทั้งหมดที่เคยคุยมาในเซสชันนี้ บนหน้าจอ
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # 5. ช่องสำหรับรับคำถามใหม่จากผู้ใช้ (Chat Input)
    if user_input := st.chat_input("พิมพ์คำถามของคุณที่นี่..."):

        # แสดงคำถามของผู้ใช้บนหน้าจอทันที
        with st.chat_message("user"):
            st.markdown(user_input)

        # บันทึกคำถามลงในประวัติ
        st.session_state.messages.append({"role": "user", "content": user_input})

        # เตรียมแปลงประวัติทั้งหมดให้อยู่ในรูปแบบที่ API ของ Gemini เข้าใจ
        # เพื่อให้โมเดลสามารถเข้าใจบริบทการคุยก่อนหน้าได้
        api_contents = []
        for msg in st.session_state.messages:
            role_mapping = "user" if msg["role"] == "user" else "model"
            api_contents.append(
                types.Content(
                    role=role_mapping,
                    parts=[types.Part.from_text(text=msg["content"])]
                )
            )

        # 6. ส่งคำถามและประวัติทั้งหมดไปให้ AI ประมวลผล
        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            message_placeholder.markdown("*กำลังคิด...*")

            try:
                # เรียกใช้โมเดลระดับท็อปที่ประมวลผลเร็วและฟรีอย่าง gemini-2.5-flash
                response = client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=api_contents
                )
                ai_response = response.text

                # แสดงคำตอบของ AI บนหน้าจอ
                message_placeholder.markdown(ai_response)

                # บันทึกคำตอบของ AI ลงในประวัติ
                st.session_state.messages.append({"role": "assistant", "content": ai_response})

            except Exception as e:
                st.error(f"เกิดข้อผิดพลาดในการเชื่อมต่อ: {e}")