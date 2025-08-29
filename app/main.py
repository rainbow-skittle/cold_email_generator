import streamlit as st

# st.set_page_config must be the first Streamlit command and called only once
st.set_page_config(layout="wide", page_title="Cold Email Generator", page_icon="📧")

from langchain_community.document_loaders import WebBaseLoader
import onnxruntime
from chains import Chain
from portfolio import Portfolio
from utils import clean_text

# Custom CSS for UI improvement (no external images)
st.markdown("""
    <style>
    .main {
        background-color: #f0f4fc;
        border-radius: 12px;
        padding: 2rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.04);
    }
    .stTextInput>div>input {
        background-color: #e3eafc;
        border-radius: 8px;
        color: #1a237e;
        font-weight: 500;
    }
    .stButton>button {
        background-color: #2563eb;
        color: white;
        border-radius: 8px;
        font-size: 18px;
        padding: 0.5em 2em;
        margin-top: 10px;
    }
    .stCode {
        background-color: #e3eafc !important;
        color: #1a237e !important;
        border-radius: 8px;
    }
    h1 {
        color: #2563eb;
    }
    </style>
""", unsafe_allow_html=True)

def create_streamlit_app(llm, portfolio, clean_text):
    st.markdown("<div class='main'>", unsafe_allow_html=True)
    st.title("Cold Mail Generator")
    url_input = st.text_input("Enter a URL:")
    submit_button = st.button("Submit")

    if submit_button:
        try:
            loader = WebBaseLoader([url_input])
            loaded_data = loader.load()
            if not loaded_data:
                st.error("No data could be loaded from the provided URL. Please check the URL and try again.")
                return
            data = clean_text(loaded_data.pop().page_content)
            portfolio.load_portfolio()
            jobs = llm.extract_jobs(data)
            if not jobs:
                st.warning("No jobs found in the provided URL content.")
                return
            for idx, job in enumerate(jobs):
                skills = job.get('skills', [])
                links = portfolio.query_links(skills)
                email = llm.write_mail(job, links)
                st.code(email, language='markdown')
                # Download button for the generated email with unique key
                st.download_button(
                    label="Download Email",
                    data=email,
                    file_name=f"cold_email_{idx+1}.txt",
                    mime="text/plain",
                    key=f"download_email_{idx}"
                )
        except Exception as e:
            st.error(f"An Error Occurred: {e}")
    st.markdown("</div>", unsafe_allow_html=True)

if __name__ == "__main__":
    chain = Chain()
    portfolio = Portfolio()
    create_streamlit_app(chain, portfolio, clean_text)
