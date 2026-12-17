"""Web page for the AI Marketing Compliance Checker (runs on Streamlit)."""
import datetime
import os

import streamlit as st

from checker import ai_review
from pii import strip_personal_data
from rules import run_rules

DAILY_AI_LIMIT = 30      # max AI reviews per day across all visitors, to protect the API budget
MAX_CHARACTERS = 1500    # longest copy the page accepts

# Load the API key from Streamlit's secrets when running online
try:
    if "ANTHROPIC_API_KEY" in st.secrets:
        os.environ["ANTHROPIC_API_KEY"] = st.secrets["ANTHROPIC_API_KEY"]
except Exception:
    pass  # no secrets file when running locally; .env is used instead


@st.cache_resource
def usage():
    """Shared counter of AI reviews used today."""
    return {"date": datetime.date.today(), "count": 0}


def ai_reviews_left():
    counter = usage()
    if counter["date"] != datetime.date.today():
        counter["date"], counter["count"] = datetime.date.today(), 0
    return DAILY_AI_LIMIT - counter["count"]


st.set_page_config(page_title="Marketing Compliance Checker", page_icon="✅")
st.title("UK Marketing Compliance Checker")
st.write("Paste an ad, email or social post. It checks the copy against the CAP Code, "
         "PECR and UK GDPR, then suggests a safer version.")

channel = st.radio("What is it?", ["ad", "email", "social"], horizontal=True,
                   format_func=lambda c: {"ad": "Ad", "email": "Email", "social": "Social post"}[c])
copy = st.text_area("Your copy", height=180, max_chars=MAX_CHARACTERS,
                    placeholder="Our BEST ever sale ends tonight! Free delivery on all orders.")
want_ai = st.checkbox("Include AI review and rewrite", value=True)

if st.button("Check my copy", type="primary"):
    if not copy.strip():
        st.warning("Paste some copy first.")
        st.stop()

    clean, removed = strip_personal_data(copy)
    flags = run_rules(clean, channel)

    if removed:
        st.info("Personal data removed before checking: " + ", ".join(removed))

    st.subheader("Rule checks")
    if not flags:
        st.success("No issues found by the rule checks.")
    for rule in flags:
        st.error(f"**{rule['name']}** ({rule['rule']})\n\n{rule['why']}\n\n**Fix:** {rule['fix']}")

    if want_ai:
        st.subheader("AI review")
        if ai_reviews_left() <= 0:
            st.warning("The free AI reviews for today have been used. The rule checks above still work.")
        else:
            with st.spinner("Reviewing..."):
                try:
                    review = ai_review(clean, channel, flags)
                    usage()["count"] += 1
                    st.text(review)
                except Exception:
                    st.warning("The AI review isn't available right now. The rule checks above still work.")

st.divider()
st.caption("A first check, not legal advice. A flag means 'check this', not 'this is illegal'. "
           "Built by Naomi Ogunniran · Source on GitHub: github.com/NaomiTobi2003/ai-marketing-compliance-checker")