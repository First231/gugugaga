import streamlit as st
from google import genai

st.set_page_config(page_title="Debug Mode", page_icon="🚨")

# 1. ข้อความยืนยันว่าโค้ดใหม่อัปเดตจริงหรือไม่
st.title("🚨 DEBUG MODE - ตรวจสอบระบบ")
st.warning("ถ้าคุณเห็นหน้าจอนี้ แสดงว่า Streamlit ดึงโค้ดใหม่มารันเรียบร้อยแล้ว!")

# 2. ดึง API Key
api_key = None
if "GEMINI_API_KEY" in st.secrets:
    api_key = st.secrets["GEMINI_API_KEY"]
else:
    api_key = st.sidebar.text_input("ใส่ API Key เพื่อทดสอบ:", type="password")

if not api_key:
    st.info("กรุณากรอก API Key ในแถบด้านซ้าย")
    st.stop()

# 3. ดึงรายชื่อโมเดลทั้งหมดที่ Key ของคุณมีสิทธิ์ใช้
st.subheader("📋 รายชื่อโมเดลที่บัญชีของคุณใช้ได้จริงในปัจจุบัน:")

try:
    client = genai.Client(api_key=api_key)
    
    # ดึงรายการโมเดลจริงจาก Google API
    model_count = 0
    for model in client.models.list():
        st.code(model.name)
        model_count += 1
        
    if model_count == 0:
        st.error("❌ ไม่พบโมเดลใดๆ ที่ใช้งานได้กับ API Key นี้")
    else:
        st.success(f"✅ ดึงรายชื่อโมเดลสำเร็จทั้งหมด {model_count} ตัว")

except Exception as e:
        st.error(f"❌ เกิดข้อผิดพลาดในการเชื่อมต่อกับ Google: {e}")
