# AI Research Agent

A single-agent research app built with CrewAI, Groq (`openai/gpt-oss-120b`),
DuckDuckGo search and Streamlit.

## Deploy on Streamlit Community Cloud
1. Create a free Groq API key at https://console.groq.com/keys
2. Upload these files to a GitHub repository.
3. At https://share.streamlit.io create an app with main file `app.py`.
4. In Advanced settings choose Python 3.12 and add this secret:

       GROQ_API_KEY = "your_key_here"

Never put your real key in any file on GitHub.
