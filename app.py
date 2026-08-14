import tempfile
from pathlib import Path

import streamlit as st

from src.main import run_pipeline

st.set_page_config(page_title="PII Redaction Tool", page_icon="🛡️")
st.title("PII Redaction Tool")
st.caption("Upload a DOCX file to redact personally identifiable information.")

uploaded_file = st.file_uploader("Choose a DOCX file", type=["docx"])

if uploaded_file is not None:
    with tempfile.TemporaryDirectory() as tmp_dir:
        input_path = Path(tmp_dir) / uploaded_file.name
        output_path = Path(tmp_dir) / f"redacted_{uploaded_file.name}"

        input_path.write_bytes(uploaded_file.getvalue())

        with st.spinner("Processing document..."):
            result = run_pipeline(str(input_path), str(output_path), evaluate=False, debug=False)

        st.success("Document processed successfully.")
        st.write(result)

        with open(output_path, "rb") as f:
            st.download_button(
                label="Download redacted DOCX",
                data=f.read(),
                file_name=output_path.name,
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
else:
    st.info("Please upload a DOCX file to begin.")
