import os
import json
import requests
import streamlit as st

# Load API key from system environment
api_key = os.environ.get("GROQ_API_KEY")
api_base = "https://api.groq.com/openai/v1"
model = "llama3-70b-8192"

SAVE_DIR = "saved_chapters"
os.makedirs(SAVE_DIR, exist_ok=True)

st.set_page_config(page_title="Eight Heavens Novel Writer", layout="wide")
st.title("📚 Eight Heavens: Magical Fantasy Novel Generator")

# Load chapters from files
def load_all_chapters():
    chapters = []
    summaries = []
    files = sorted([f for f in os.listdir(SAVE_DIR) if f.startswith("chapter_") and f.endswith(".json")],
                   key=lambda x: int(x.split("_")[1].split(".")[0]))
    for file in files:
        with open(os.path.join(SAVE_DIR, file), "r", encoding="utf-8") as f:
            data = json.load(f)
            chapters.append(data["chapter_text"])
            summaries.append(data["summary"])
    return chapters, summaries

# Store them in session state
if "chapters" not in st.session_state or "summaries" not in st.session_state:
    st.session_state.chapters, st.session_state.summaries = load_all_chapters()

# Default lore
default_lore = """
The novel is set in a magical fantasy universe of the Eight Heavens — eight realms separated by divine boundaries ruled by powerful gods and goddesses. Peace was shattered when mythical beings emerged from the void—creatures so colossal and ancient, they devour planets, stars, and entire civilizations.

As entire worlds perished, even gods rose to fight—and fell. Devils and darkness appeared with the destruction of balance. A divine conspiracy surfaced. The beloved princess of one Heaven, betrothed to a high god, was murdered.

Reborn on a mysterious magical island with her past memories intact, she cultivates as a human. The continent she is reborn in is tormented by a long war between light and darkness. Sects have made devilish pacts for power, and civilians suffer in chaos.

From this island, the reborn princess begins her journey.

The story should preserve deep world-building, explore the psychology and motivations of characters, and richly describe settings. Every chapter must feel cinematic, emotionally engaging, and logically connected.
"""

# Call Groq API
def call_groq_chat(prompt, system_message, temperature=0.95, max_tokens=7000):
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    data = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_message},
            {"role": "user", "content": prompt}
        ],
        "temperature": temperature,
        "max_tokens": max_tokens
    }
    response = requests.post(f"{api_base}/chat/completions", headers=headers, json=data)
    if response.status_code == 200:
        return response.json()['choices'][0]['message']['content'].strip()
    else:
        st.error(f"API Error {response.status_code}: {response.text}")
        return ""

# Generate and auto-expand chapter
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
- Write at least 1500 words.
- End with intrigue or suspense.

Start Chapter {chapter_number} now:
"""
    full_text = call_groq_chat(prompt, "You are a novelist helping to write an immersive fantasy story.")
    word_count = len(full_text.split())

    # Try to auto-expand until at least 1500 words or max 2 attempts
    attempt = 1
    while word_count < 1500 and attempt <= 2:
        continuation_prompt = f"""
The following is the beginning of Chapter {chapter_number} of the novel "Eight Heavens":
{full_text}

Continue writing the chapter to expand it to at least 1500 words.
Ensure continuity, immersive descriptions, and emotional depth.
Do not summarize or recap — continue seamlessly from where it ended.
"""
        continuation = call_groq_chat(continuation_prompt, "You are continuing a fantasy chapter.", max_tokens=2048)
        full_text += "\n\n" + continuation
        word_count = len(full_text.split())
        attempt += 1

    return full_text

# Summarize chapter
def summarize_chapter(chapter_text):
    prompt = f"Summarize this chapter in 4-5 sentences to maintain continuity for future chapters:\n\n{chapter_text}"
    return call_groq_chat(prompt, "You are a skilled editor summarizing chapters for a fantasy novel.", temperature=0.5, max_tokens=512)

# Save chapter to file
def save_chapter_file(chapter_number, chapter_text, summary):
    chapter_data = {
        "chapter_number": chapter_number,
        "chapter_text": chapter_text,
        "summary": summary
    }
    filename = os.path.join(SAVE_DIR, f"chapter_{chapter_number}.json")
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(chapter_data, f, ensure_ascii=False, indent=2)

# Sidebar Settings
with st.sidebar:
    st.header("🛠️ Novel Settings")
    lore = st.text_area("🌌 World Lore", value=default_lore, height=300)
    existing_chapter_count = len(st.session_state.chapters)
    selected_chapter = st.selectbox(
        "📖 Select Chapter to Generate",
        options=[i + 1 for i in range(existing_chapter_count + 1)],
        index=existing_chapter_count
    )

# Main area to generate selected chapter
st.subheader(f"✨ Generate Chapter {selected_chapter}")
if st.button("🚀 Generate Chapter"):
    if not api_key:
        st.error("🚫 GROQ_API_KEY not found in system environment variables.")
    else:
        previous_summary = "\n".join(st.session_state.summaries[:selected_chapter - 1])
        with st.spinner("Summoning divine inspiration..."):
            chapter_text = generate_chapter(selected_chapter, lore, previous_summary)
            word_count = len(chapter_text.split())
            st.info(f"📝 Chapter {selected_chapter} has **{word_count} words**.")
            if word_count < 1500:
                st.warning("⚠️ This chapter is still under 1500 words even after expansion.")
            summary = summarize_chapter(chapter_text)
            if len(st.session_state.chapters) >= selected_chapter:
                st.session_state.chapters = st.session_state.chapters[:selected_chapter - 1]
                st.session_state.summaries = st.session_state.summaries[:selected_chapter - 1]
            st.session_state.chapters.append(chapter_text)
            st.session_state.summaries.append(summary)
            save_chapter_file(selected_chapter, chapter_text, summary)
            st.success(f"✅ Chapter {selected_chapter} generated and saved!")
            st.text_area(f"📘 Chapter {selected_chapter}", value=chapter_text, height=400)

# Show saved chapters
if st.session_state.chapters:
    st.subheader("📚 All Chapters")
    for i, (ch, summ) in enumerate(zip(st.session_state.chapters, st.session_state.summaries)):
        with st.expander(f"📖 Chapter {i + 1}"):
            st.markdown(f"**Summary:** {summ}")
            st.text_area(f"Chapter {i + 1}", value=ch, height=300, key=f"chapter_{i+1}")

# Full novel download
if st.session_state.chapters:
    full_novel_text = "\n\n".join([f"--- Chapter {i+1} ---\n\n{ch}" for i, ch in enumerate(st.session_state.chapters)])
    st.download_button("📥 Download Full Novel as TXT", full_novel_text, "eight_heavens_novel.txt", "text/plain")
