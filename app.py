"""Passport Data Extractor (Streamlit).

Upload a passport photo or scan; the app reads the MRZ (the two <<< lines at the bottom),
checks its check digits and shows the details. Nothing is stored or sent anywhere.

Run with:  streamlit run app.py
"""

import io
import json

import streamlit as st
from PIL import Image, ImageOps

import mrz_utils

try:  # iPhone photos (HEIC)
    from pillow_heif import register_heif_opener

    register_heif_opener()
    IMAGE_TYPES = ["jpg", "jpeg", "png", "heic", "heif"]
except ImportError:  # pragma: no cover
    IMAGE_TYPES = ["jpg", "jpeg", "png"]

st.set_page_config(page_title="Passport Data Extractor", page_icon="🛂", layout="wide")


@st.cache_data(show_spinner=False)
def read_passport(image_bytes: bytes):
    """Return (mrz_dict or None, full OCR text). Cached so reruns are instant."""
    from passporteye import read_mrz
    import pytesseract

    image = ImageOps.exif_transpose(Image.open(io.BytesIO(image_bytes))).convert("RGB")
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")

    mrz = read_mrz(io.BytesIO(buffer.getvalue()))
    if mrz is None:  # try again rotated, for sideways photos
        for angle in (90, 270, 180):
            rotated = io.BytesIO()
            image.rotate(angle, expand=True).save(rotated, format="PNG")
            mrz = read_mrz(io.BytesIO(rotated.getvalue()))
            if mrz is not None:
                break
    text = pytesseract.image_to_string(image)
    return (mrz.to_dict() if mrz is not None else None), text


st.title("🛂 Passport Data Extractor")
st.caption("Your image is processed in memory only and never saved.")

uploaded = st.file_uploader("Upload a passport photo or scan", type=IMAGE_TYPES)
if uploaded is None:
    st.info("Tip: use a sharp, well-lit photo where the two lines at the bottom are fully visible.")
    st.stop()

image_bytes = uploaded.getvalue()
left, right = st.columns([1, 1])
with left:
    st.image(ImageOps.exif_transpose(Image.open(io.BytesIO(image_bytes))), caption=uploaded.name,
             use_container_width=True)

with right:
    with st.spinner("Reading passport..."):
        try:
            mrz, text = read_passport(image_bytes)
        except Exception as err:  # e.g. Tesseract not installed
            st.error(f"OCR failed: {err}")
            st.caption("Make sure Tesseract is installed (see README).")
            st.stop()

    if mrz is None:
        st.error("No machine-readable zone (MRZ) found. Try a clearer or straighter photo.")
    else:
        result = mrz_utils.summarize(mrz)
        if result["all_checks_pass"]:
            st.success("✅ MRZ read and all check digits are correct.")
        else:
            failed = [k for k, ok in result["checks"].items() if not ok]
            st.warning("⚠️ Some check digits don't match, so OCR may have misread: " + ", ".join(failed))
        if result["Status"] == "Expired":
            st.error("This passport has expired.")

        fields = {k: v for k, v in result.items() if k not in ("checks", "all_checks_pass")}
        st.table({"Field": list(fields), "Value": [str(v) for v in fields.values()]})
        st.download_button("Download as JSON", json.dumps(fields, indent=2),
                           file_name="passport.json", mime="application/json")

with st.expander("🔍 Full extracted text"):
    st.text(text or "(no text found)")
if mrz is not None:
    with st.expander("Raw MRZ"):
        st.code(mrz.get("raw_text", ""))
