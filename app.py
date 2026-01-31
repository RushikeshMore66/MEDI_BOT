import streamlit as st
from pipeline import classify_query,extract_medicine_name,normalize_drug_name,fetch_fda_data,parse_drug_label,build_medical_context,generate_safe_response

st.set_page_config(
    page_title="Medical Advisor",
    page_icon="🩺",
    layout="centered"
)

st.markdown("## 🏥 Intelligent Medical Assistant")
st.caption("Evidence-based medicine information")

query = st.text_input(
    "Drug or medication query",
    placeholder="e.g. Paracetamol, dosage of ibuprofen, side effects of aspirin"
)
if query:
    with st.spinner("Retrieving trusted medical data..."):

        intent = classify_query(query)

        if intent == "DISEASE_INFO":
            st.warning(
                "This assistant provides medicine-related information only. "
                "Disease diagnosis or treatment is not supported."
            )

        else:
            medicine = extract_medicine_name(query)
            if not medicine:
                st.error("Could not identify a medicine name.")
            else:
                normalized = normalize_drug_name(medicine)
                raw = fetch_fda_data(normalized)

                if not raw:
                    st.info(
                        "This medicine does not have publicly available FDA labeling. "
                        "Information may vary by country."
                    )
                    st.stop()

                sections = parse_drug_label(raw)

                if sections.get("Warnings"):
                    st.warning("⚠️ Important Safety Warnings available")
                    st.markdown("### 🔍 Interpreted Query")

                    st.info(
                        f"""
                        **Intent:** {intent.replace('_', ' ').title()}  
                        **Identified Drug:** {normalized}
                        """
                    )
                    st.markdown("### 📄 Verified Medical Information")

                    for section, content in sections.items():
                        if content:
                            with st.expander(section, expanded=(section == "Warnings")):
                                for line in content:
                                    st.write(f"- {line}")   

                    answer = generate_safe_response(llm, query, context)

                    st.markdown("### 🩺 Medical Information")
                    st.write(answer)

                    st.caption("⚠️ This information is for educational purposes only and is not medical advice.")

                    st.divider()
                    st.caption(
                        "⚠️ This application provides informational content based on official drug labeling. "
                        "It does not provide medical advice, diagnosis, or treatment recommendations. "
                        "Always consult a qualified healthcare professional."
                    )