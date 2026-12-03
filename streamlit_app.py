import os
import streamlit as st
from phi.agent import Agent
from phi.model.groq import Groq
from phi.tools.duckduckgo import DuckDuckGo
import bleach
import logging
import re

logging.basicConfig(level=logging.INFO)

# Configure GROQ_API_KEY in the deployment environment or Streamlit secrets.
GROQ_API_KEY = st.secrets.get("GROQ_API_KEY", os.getenv("GROQ_API_KEY"))
if not GROQ_API_KEY:
    st.error("Missing GROQ_API_KEY. Configure it in Streamlit secrets or the environment.")
    st.stop()

search_agent = Agent(
    name="Web Agent",
    description="Agent for searching content from the web.",
    model=Groq(id="llama-3.3-70b-versatile", api_key=GROQ_API_KEY),
    tools=[DuckDuckGo()],
    instructions=["Always include the sources."],
    markdown=True,
    show_tool_calls=True
)

st.title("Web Search Agent")
user_query = st.text_input("Enter your query:")

@st.cache_data
def get_search_results(query):
    try:
        return search_agent.run(query)
    except Exception as e:
        logging.error("Error during search: %s", e)
        st.error("An error occurred while processing your request. Please try again.")
        return None

def extract_urls(text):
    """Extract all URLs from the given text."""
    url_pattern = re.compile(r'https?://\\S+|www\\.\\S+')
    return url_pattern.findall(text)

if user_query:
    if not user_query.strip():
        st.warning("Please enter a valid query.")
    else:
        with st.spinner("Processing..."):
            response = get_search_results(user_query)
            if response:
                response_text = response.content if hasattr(response, "content") else str(response)
                cleaned_response = bleach.clean(
                    response_text,
                    tags=bleach.sanitizer.ALLOWED_TAGS,
                    attributes=bleach.sanitizer.ALLOWED_ATTRIBUTES
                )
                st.markdown(cleaned_response)
                urls = extract_urls(cleaned_response)
                if urls:
                    st.subheader("Generated URLs:")
                    for url in urls:
                        st.markdown(f"- [{url}]({url})")
