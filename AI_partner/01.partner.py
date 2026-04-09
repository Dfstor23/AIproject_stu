import streamlit as st
import os
from openai import OpenAI
from pyarrow.lib import read_message
from datetime import datetime
import json

st.set_page_config(
    page_title="AI_chat",
    page_icon="👽",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': 'https://www.extremelycoolapp.com/help',
        'Report a bug': "https://www.extremelycoolapp.com/bug",
        'About': "# This is a header. This is an *extremely* cool app!"
    }
)

def save_session():
    #构建新的会话对象
    if st.session_state.cur_massage:
        session_data = {
            "AIname": st.session_state.AIname,
            "AIcharacter": st.session_state.AIcharacter,
            "cur_massage": st.session_state.cur_massage,
            "messages": st.session_state.messages,
        }
        #健壮性判断，当前路径下是否存在该文件夹，没有则创建
        if not os.path.exists("sessions"):
            os.mkdir("sessions")

        #保存会话状态
        with open(f"sessions/{st.session_state.cur_massage}.json", "w", encoding="utf-8") as f:
            json.dump(session_data, f,ensure_ascii=False, indent=2)

st.title("Chating")
st.logo("picture/fei.png")


AI_prompt = "你是一个%s的AI助手，你的名字叫%s，请你用亲近的语气回答用户问题"
User_prompt = st.chat_input()

if 'messages' not in st.session_state:
    st.session_state.messages = []

if 'AIname' not in st.session_state:
    st.session_state.AIname = "小岸"

if 'AIcharacter' not in st.session_state:
    st.session_state.AIcharacter = "非常聪明但是对人类的情感感到懵懂"

if "cur_massage" not in st.session_state:
    st.session_state.cur_massage = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

for message in st.session_state.messages:
    st.chat_message(message["role"]).write(message["content"])


with st.sidebar:
    title = st.subheader("AI控制面板")

    #新建会话
    if st.button("新建会话",width="stretch",icon="✏️"):
        #1.保存当前会话信息
        save_session()

        #2.新建新的一轮会话
        if st.session_state.massage:
            st.session_state.messages = []
            st.session_state.cur_massage = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            save_session()
            st.rerun()

    title_ = st.subheader("AI助手信息")
    AIname = st.text_input("昵称",value=st.session_state.AIname)
    if AIname:
        st.session_state.AIname = AIname

    AIcharacter = st.text_area("性格",value=st.session_state.AIcharacter)
    if AIcharacter:
        st.session_state.AIcharacter = AIcharacter


client = OpenAI(api_key=os.environ.get('DEEPSEEK_API_KEY'), base_url="https://api.deepseek.com")

if User_prompt:
    st.chat_message("user").write(User_prompt)
    print(f"用户所给提示词：{User_prompt}")
    st.session_state.messages.append({"role": "user", "content": User_prompt})

    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system","content": AI_prompt % (st.session_state.AIname,st.session_state.AIcharacter)},
            *st.session_state.messages
            #{"role": "user", "content": User_prompt},
        ],
        stream=True
    )

    # 非流式输出的解析方式
    # st.chat_message("assistant").write(response.choices[0].message.content)
    # print(f"模型返回内容：{response.choices[0].message.content}")

    #流式输出
    res_message = st.empty()
    full_response = ""
    for chunk in response:
        if chunk.choices[0].delta.content is not None:
            content = chunk.choices[0].delta.content
            full_response += content
        res_message.chat_message("AI").write(full_response)
    print(f"模型返回内容：{full_response}")

    st.session_state.messages.append({"role": "assistant", "content": full_response})



# name = st.text_input("请输入：")
# st.write(f"{name}")
#
# passwork = st.text_input("密码：",type = "password")
# st.write(f"{passwork}")



