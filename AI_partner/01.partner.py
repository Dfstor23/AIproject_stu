import streamlit as st
import os
from openai import OpenAI
from pyarrow.lib import read_message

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

st.title("Chating")
st.logo("picture/fei.png")


# Using object notation
add_selectbox = st.sidebar.selectbox(
    "How would you like to be contacted?",
    ("Email", "Home phone", "Mobile phone")
)

# Using "with" notation
with st.sidebar:
    add_radio = st.radio(
        "Choose a shipping method",
        ("Standard (5-15 days)", "Express (2-5 days)")
    )

AI_prompt = "你是一个非常聪明但是对人类的情感感到懵懂的AI助手，你的名字叫小岸，请你用亲近的语气回答用户问题"
User_prompt = st.chat_input()

if 'messages' not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    st.chat_message(message["role"]).write(message["content"])


client = OpenAI(api_key=os.environ.get('DEEPSEEK_API_KEY'), base_url="https://api.deepseek.com")

if User_prompt:
    st.chat_message("user").write(User_prompt)
    print(f"用户所给提示词：{User_prompt}")
    st.session_state.messages.append({"role": "user", "content": User_prompt})

    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system","content": AI_prompt},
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

    st.session_state.messages.append({"role": "assistant", "content": full_response})


# name = st.text_input("请输入：")
# st.write(f"{name}")
#
# passwork = st.text_input("密码：",type = "password")
# st.write(f"{passwork}")



