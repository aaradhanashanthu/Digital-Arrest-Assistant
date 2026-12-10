import re

STOP_WORDS = {
    "a", "an", "the", "is", "are", "am", "was", "were", "be", "to", "of", "in", "on",
    "for", "and", "or", "if", "i", "me", "my", "you", "your", "it", "this", "that",
    "what", "how", "do", "does", "did", "can", "should", "will", "would", "with",
    "at", "by", "from", "about", "who", "where", "when", "which", "there", "any",
    "have", "has", "had", "so", "some", "they", "them", "he", "she", "we", "our",
    "not", "no", "yes", "please", "tell", "get", "got", "someone", "somebody",
    "via", "such", "as", "but", "may", "every", "go", "click", "give", "using",
    "which", "who", "their", "these", "those", "also", "u", "ur",
}

SYNONYMS = {
    "cop": ["police"], "officer": ["police"], "cbi": ["police"],
    "fake": ["pretend", "fraud"], "scam": ["fraud"], "scammer": ["fraud"],
    "fraudster": ["fraud"], "impersonat": ["pretend"],
    "complain": ["complaint", "report"], "complaint": ["report"],
    "helpline": ["helpline", "1930"], "lost": ["lost", "victim"],
    "cheat": ["fraud", "victim"], "message": ["sms", "message"], "text": ["sms"],
    "private": ["confidential"], "secret": ["confidential"], "safe": ["confidential"],
}


def simplify(word):
    word = word.lower()
    for ending in ("ing", "ed", "es", "s"):
        if word.endswith(ending) and len(word) - len(ending) >= 4:
            return word[: -len(ending)]
    return word


def keywords(text):
    words = re.findall(r"[a-zA-Z0-9]+", text.lower())
    result = set()
    for w in words:
        if w in STOP_WORDS:
            continue
        w = simplify(w)
        result.add(w)
        for key, extra in SYNONYMS.items():
            if w.startswith(key):
                result.update(simplify(e) for e in extra)
    return result


def load_facts(path):
    facts = []
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    for line in lines[1:]:
        if line.strip() == "":
            continue
        fact_id, fact, source = [part.strip() for part in line.split("|")]
        facts.append({"id": fact_id, "fact": fact, "source": source,
                      "keywords": keywords(fact)})
    return facts


def find_answer(question, facts, min_score=2, max_results=2):
    q = keywords(question)
    scored = []
    for fact in facts:
        score = len(q & fact["keywords"])
        if score >= min_score:
            scored.append((score, fact))
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [fact for score, fact in scored[:max_results]]


# ---------------- The web page (Streamlit) ----------------
import streamlit as st

FACT_SHEET_PATH = "data/fact_sheet.txt"
I_DONT_KNOW = ("I don't know. My official fact sheet does not have this information. "
               "If you have lost money, the official cyber crime helpline is 1930.")

st.set_page_config(page_title="Digital Arrest Scam Assistant", page_icon="🛡️")
st.title("🛡️ Digital Arrest Scam Assistant")
st.caption("I answer ONLY from official government facts (Sanchar Saathi - Chakshu "
           "and cybercrime.gov.in). If I don't know, I say so.")

facts = load_facts(FACT_SHEET_PATH)

question = st.text_input("Type your question or paste the suspicious message:")

if st.button("Ask"):
    if question.strip() == "":
        st.info("Please type a question first.")
    else:
        results = find_answer(question, facts)
        if not results:
            st.error(I_DONT_KNOW)
        else:
            st.success("Here is what the official fact sheet says:")
            for fact in results:
                st.markdown(f"**[{fact['id']}]** {fact['fact']}")
                st.caption(f"Source: {fact['source']}")