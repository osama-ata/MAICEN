import streamlit as st
from neo4j.exceptions import AuthError, ServiceUnavailable
from src.app_presenter import (
    get_connection_overview,
    get_query_result_views,
    read_assignment_solution,
    read_manifest,
    run_assignment_with_logs,
    verify_connection,
)

st.set_page_config(page_title="IFC Graph Assignment", page_icon="📘", layout="wide")
st.title("📘 IFC to Graph Assignment")

overview = get_connection_overview()

st.subheader("Connection Details")
st.text(f"URI: {overview['uri']}")
st.text(f"Username: {overview['username']}")
st.text(f"Password: {overview['masked_password']}")

if not overview["is_valid"]:
    st.error("❌ Missing configuration! Please check your .env file.")
    st.stop()

st.write("---")

col_a, col_b = st.columns(2)

with col_a:
    if st.button("Test Connection", type="primary", width="stretch"):
        with st.spinner("Connecting to Neo4j..."):
            try:
                db_info = verify_connection()
                st.success("🎉 Successfully connected to Neo4j!")
                st.json(db_info)

            except AuthError as ae:
                st.error(
                    "❌ Authentication Failed! Please check your username and password."
                )
                st.exception(ae)
            except ServiceUnavailable as su:
                st.error(
                    "❌ Service Unavailable! Please check your URI, internet connection, or if the database is running."
                )
                st.exception(su)
            except Exception as e:
                st.error("❌ An unexpected error occurred.")
                st.exception(e)

with col_b:
    skip_import = st.checkbox("Skip IFC import", value=True)
    clear_db = st.checkbox("Clear database before import", value=True)
    if st.button("Run Assignment Workflow", width="stretch"):
        with st.spinner("Running assignment workflow..."):
            try:
                logs = run_assignment_with_logs(
                    skip_import=skip_import,
                    clear_db=clear_db,
                )
                st.success("Workflow completed. Results exported to docs/results.")
                with st.expander("Workflow logs", expanded=True):
                    st.code(logs or "No output captured.", language="text")
            except Exception as e:
                st.error("Workflow failed.")
                st.exception(e)

st.write("---")

tab_solution, tab_manifest, tab_queries = st.tabs(
    ["Assignment Solution", "Latest Manifest", "Query Results"]
)

with tab_solution:
    st.markdown(read_assignment_solution())

with tab_manifest:
    st.markdown(read_manifest())

with tab_queries:
    st.caption(
        "Each section shows the Cypher source and the exported CSV result table."
    )
    for query_view in get_query_result_views():
        with st.expander(
            f"{query_view['query_name']} ({query_view['row_count']} rows)",
            expanded=False,
        ):
            st.code(query_view["cypher"], language="cypher")

            if not query_view["has_csv"]:
                st.warning(f"CSV not found: {query_view['csv_path']}")
            elif query_view["row_count"] == 0:
                st.info("CSV exists but returned 0 rows.")
            else:
                st.dataframe(query_view["rows"], width="stretch")
