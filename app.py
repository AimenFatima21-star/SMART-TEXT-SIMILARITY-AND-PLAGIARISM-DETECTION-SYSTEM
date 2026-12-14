"""
app.py
Streamlit User Interface for Smart Text Similarity & Plagiarism Detection System.
Owner: Member 3 (Input, Preprocessing, and Interface)
"""

import streamlit as st
from preprocessing import preprocess_pair
from lcs import lcs_full_analysis
from edit_distance import edit_distance, edit_operations


def compute_edit_similarity(dist: int, m: int, n: int) -> float:
    """Normalized Levenshtein similarity percentage: (1 - dist / max(m, n)) * 100."""
    denom = max(m, n)
    if denom == 0:
        return 0.0
    return round((1.0 - dist / denom) * 100.0, 2)


st.set_page_config(
    page_title="Smart Text Similarity System",
    layout="wide"
)

st.title("Smart Text Similarity & Plagiarism Detection System")
st.caption("Dynamic Programming: Longest Common Subsequence (LCS) & Levenshtein Edit Distance")

# ----------------------------------------------------------------------
# 1. Input Section (Upload .txt files or paste text)
# ----------------------------------------------------------------------
col1, col2 = st.columns(2)

with col1:
    st.subheader("Document A")
    file_a = st.file_uploader("Upload Document A (.txt)", type=["txt"], key="file_a")
    text_a = st.text_area("Or paste Text A here:", height=200, key="text_a")
    if file_a is not None:
        text_a = file_a.read().decode("utf-8", errors="replace")

with col2:
    st.subheader("Document B")
    file_b = st.file_uploader("Upload Document B (.txt)", type=["txt"], key="file_b")
    text_b = st.text_area("Or paste Text B here:", height=200, key="text_b")
    if file_b is not None:
        text_b = file_b.read().decode("utf-8", errors="replace")

# ----------------------------------------------------------------------
# 2. Preprocessing & Comparison Options
# ----------------------------------------------------------------------
st.markdown("---")
opt1, opt2, opt3 = st.columns(3)

with opt1:
    mode = st.selectbox(
        "Comparison Mode:",
        ["token", "char"],
        format_func=lambda x: "Words (Tokens)" if x == "token" else "Characters"
    )
with opt2:
    case_sensitive = st.checkbox("Case-sensitive", value=False)
with opt3:
    remove_punct = st.checkbox("Remove Punctuation", value=False)

# ----------------------------------------------------------------------
# 3. Run Comparison
# ----------------------------------------------------------------------
if st.button("Compare Documents", type="primary"):
    if not text_a or not text_a.strip():
        st.error("Document A is empty. Please enter text or upload a .txt file.")
    elif not text_b or not text_b.strip():
        st.error("Document B is empty. Please enter text or upload a .txt file.")
    else:
        # Preprocess both inputs identically
        seq_a, seq_b = preprocess_pair(
            text_a,
            text_b,
            mode=mode,
            case_sensitive=case_sensitive,
            remove_punctuation=remove_punct
        )

        # Run LCS algorithm (Member 1)
        lcs_res = lcs_full_analysis(seq_a, seq_b)
        m, n = lcs_res["m"], lcs_res["n"]

        # Run Levenshtein Edit Distance algorithm (Member 2)
        dist = edit_distance(seq_a, seq_b)
        edit_sim = compute_edit_similarity(dist, m, n)
        ops = edit_operations(seq_a, seq_b)

        # --------------------------------------------------------------
        # 4. Results Display
        # --------------------------------------------------------------
        st.markdown("---")
        st.subheader("Similarity Results")
        res1, res2, res3 = st.columns(3)
        res1.metric("LCS Similarity", f"{lcs_res['similarity']:.2f}%", f"LCS Length: {lcs_res['length']}")
        res2.metric("Edit Distance Similarity", f"{edit_sim:.2f}%", f"Edit Distance: {dist}")
        res3.metric("Input Lengths (m, n)", f"{m} vs {n}", f"Unit: {mode}")

        st.caption(
            "Note: Similarity scores indicate textual overlap for human review and do not "
            "establish academic plagiarism on their own."
        )

        # Common Subsequence (LCS)
        st.subheader("Common Subsequence (LCS)")
        separator = " " if mode == "token" else ""
        subseq_text = separator.join(lcs_res["subsequence"])
        st.info(subseq_text if subseq_text else "No common subsequence found.")

        # Edit Operations (Differences View)
        with st.expander("View Edit Distance Operations (Step-by-Step Differences)"):
            op_lines = [op.describe() for op in ops]
            st.code("\n".join(op_lines), language="text")

        # Side-by-Side Original Preview
        st.subheader("Side-by-Side Document Preview")
        view1, view2 = st.columns(2)
        view1.text_area("Original Document A", text_a, height=150, disabled=True)
        view2.text_area("Original Document B", text_b, height=150, disabled=True)