"""Reusable report-download controls for ResuCore workspaces."""

import json
import logging
import re

import streamlit as st

from services.report_export_service import generate_pdf_report


LOGGER = logging.getLogger(__name__)


def _safe_file_stem(file_stem):

    # Keep downloaded filenames portable and independent of server paths.
    stem = re.sub(r"[^a-zA-Z0-9_-]+", "_", str(file_stem))
    return stem.strip("_-")[:100] or "resucore_report"


def render_report_downloads(
    *,
    title,
    sections,
    scope,
    file_stem="resucore_report",
    subtitle=None,
    json_data=None,
):
    """Render a PDF download and optional JSON export for the current report.

    The calling module supplies already-authorized report data.
    The PDF engine does not access the database or call any AI service.
    """

    stem = _safe_file_stem(file_stem)

    try:

        pdf_data = generate_pdf_report(
            title=title,
            sections=sections,
            subtitle=subtitle,
        )

    except Exception as error:

        # Do not log candidate content or report payloads.
        LOGGER.warning(
            "PDF export failed: %s",
            type(error).__name__,
        )

        st.warning(
            "Unable to prepare the PDF report. "
            "You can retry using the current report."
        )

    else:

        st.download_button(
            label="Download PDF report ↓",
            data=pdf_data,
            file_name=f"{stem}.pdf",
            mime="application/pdf",
            key=f"{scope}_pdf_export",
            type="primary",
            use_container_width=True,
        )

    if json_data is None:
        return

    with st.expander("Advanced export (JSON)"):

        try:

            json_content = json.dumps(
                json_data,
                ensure_ascii=False,
                indent=2,
                allow_nan=False,
            )

        except (ValueError, TypeError) as error:

            LOGGER.warning(
                "JSON export failed: %s",
                type(error).__name__,
            )

            st.warning("Unable to prepare the JSON export.")

        else:

            st.download_button(
                label="Download JSON",
                data=json_content,
                file_name=f"{stem}.json",
                mime="application/json",
                key=f"{scope}_json_export",
                use_container_width=True,
            )
