import os
import openai
import streamlit as st
from dotenv import load_dotenv
import json

# Load environment variable
load_dotenv()
api_key = os.getenv("GROQ_API_KEY")

# Groq API setup
openai.api_key = api_key
openai.api_base = "https://api.groq.com/openai/v1"
model = "llama3-70b-8192"

# App title
st.set_page_config(page_title="Eight Heavens Novel Writer", layout="wide")
st.title("📚 Eight Heavens: Magical Fantasy Novel Generator")

# Session state for novel
if 'chapters' not in st.session_state:
    st.session_state.chapters = []
if 'summaries' not in st.session_state:
    st.session_state.summaries = []

# -----------------
# Global story lore
# -----------------
default_lore = """
The novel is set in a magical fantasy universe of the Eight Heavens — eight realms separated by divine boundaries ruled by powerful gods and goddesses. Peace was shattered when mythical beings emerged from the void—creatures so colossal and ancient, they devour planets, stars, and entire civilizations.

As entire worlds perished, even gods rose to fight—and fell. Devils and darkness appeared with the destruction of balance. A divine conspiracy surfaced. The beloved princess of one Heaven, betrothed to a high god, was murdered.

Reborn on a mysterious magical island with her past memories intact, she cultivates as a human. The continent she is reborn in is tormented by a long war between light and darkness. Sects have made devilish pacts for power, and civilians suffer in chaos.

From this island, the reborn princess begins her journey.

The story should preserve deep world-building, explore the psychology and motivations of characters, and richly describe settings. Every chapter must feel cinematic, emotionally engaging, and logically connected.
"""

# -----------------
# Functions
# -----------------
def generate_chapter(chapter_number, lore, previous_summary):
    prompt = f"""
You are a master fantasy novelist. Write Chapter {chapter_number} of the fantasy novel "Eight Heavens".

Story Lore:
{lore}

Use the following as summary context from previous chapters:
{previous_summary if previous_summary else "None. This is Chapter 1."}

Guidelines:
- Use highly descriptive, immersive language.
- Focus on deep emotions, psychology of each character.
- Environments must be rich, magical, and alive.
- Dialogue should reflect personality and history.
- Chapter must logically connect to previous events.
- Write around 1000–1500 words.
- End with intrigue or suspense.

Start Chapter {chapter_number} now:
"""

    response = openai.ChatCompletion.create(
        model=model,
        messages=[
            {"role": "system", "content": "You are a novelist helping to write an immersive fantasy story."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.95,
        max_tokens=4096
    )
    return response['choices'][0]['message']['content'].strip()

def summarize_chapter(chapter_text):
    summary_prompt = f"Summarize this chapter in 4-5 sentences to maintain continuity for future chapters:\n\n{chapter_text}"

    response = openai.ChatCompletion.create(
        model=model,
        messages=[
            {"role": "system", "content": "You are a skilled editor summarizing chapters for a fantasy novel."},
            {"role": "user", "content": summary_prompt}
        ],
        temperature=0.5,
        max_tokens=512
    )
    return response['choices'][0]['message']['content'].strip()

# -----------------
# Sidebar controls
# -----------------
with st.sidebar:
    st.header("🛠️ Novel Settings")
    lore = st.text_area("🌌 World Lore", value=default_lore, height=300)
    chapter_number = st.number_input("📖 Chapter Number", min_value=1, step=1, value=len(st.session_state.chapters) + 1)
    manual_paste = st.checkbox("✍️ Paste/Edit Chapter Manually")

# -----------------
# Chapter generation
# -----------------
st.subheader(f"✨ Generate Chapter {chapter_number}")
if st.button("🚀 Generate Chapter"):
    if not api_key:
        st.error("🚫 GROQ_API_KEY not found. Set it in your environment.")
    else:
        # Use previous summary if it exists
        summary_context = "\n".join(st.session_state.summaries)

        with st.spinner("Summoning divine inspiration..."):
            chapter_text = generate_chapter(chapter_number, lore, summary_context)
            summary = summarize_chapter(chapter_text)

            st.session_state.chapters.append(chapter_text)
            st.session_state.summaries.append(summary)

        st.success(f"✅ Chapter {chapter_number} generated!")
        st.text_area(f"📘 Chapter {chapter_number}", value=chapter_text, height=400)

# -----------------
# Manual editing
# -----------------
if manual_paste:
    pasted_text = st.text_area("✏️ Paste or edit your chapter content", height=300)
    if st.button("💾 Save Chapter Manually"):
        st.session_state.chapters.append(pasted_text)
        summary = summarize_chapter(pasted_text)
        st.session_state.summaries.append(summary)
        st.success("✅ Chapter saved and summarized.")

# -----------------
# Novel Preview
# -----------------
if st.session_state.chapters:
    st.subheader("📚 Full Novel So Far")
    full_text = ""
    for idx, ch in enumerate(st.session_state.chapters):
        full_text += f"\n\n--- Chapter {idx + 1} ---\n\n{ch}"

    st.text_area("📖 Full Novel", full_text, height=500)

    st.download_button(
        label="📥 Download Full Novel as TXT",
        data=full_text,
        file_name="eight_heavens_novel.txt",
        mime="text/plain"
    )

# -----------------
# Summaries Preview
# -----------------
if st.session_state.summaries:
    st.subheader("🧠 Chapter Summaries for Continuity")
    for idx, s in enumerate(st.session_state.summaries):
        st.markdown(f"**Summary of Chapter {idx + 1}:** {s}")
