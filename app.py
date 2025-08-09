
import streamlit as st
import pandas as pd
from io import BytesIO
from converter import transform_shopify_to_amazon

st.set_page_config(page_title="Shopify → Amazon Feed Builder", page_icon="🧩", layout="wide")

st.title("Shopify → Amazon Feed Builder")
st.caption("Upload your Shopify product export CSV and generate a parent-child Amazon feed for Clothing in one click.")

with st.sidebar:
    st.header("Default Settings")
    brand_fallback = st.text_input("Brand fallback (if Vendor is empty)", value="Deployed")
    feed_product_type = st.selectbox("feed_product_type (Amazon)", ["shirt","sweater","pants","dress","shorts"], index=0)
    item_type_keyword_fallback = st.selectbox("item_type_keyword fallback", ["tshirt","polo_shirt","hooded_sweatshirt","sweatshirt"], index=0)
    external_id_type = st.selectbox("external_product_id_type", ["", "1 (UPC)", "3 (EAN)"], index=0)
    external_id_type_val = external_id_type.split(" ")[0] if external_id_type else ""
    default_price = st.text_input("Default price (if blank in Shopify)", value="")
    default_qty = st.text_input("Default quantity", value="0")
    st.markdown("---")
    st.write("Tip: Leave `external_product_id_type` blank if you plan to use GTIN exemption.")

uploaded = st.file_uploader("Upload Shopify export CSV", type=["csv"])

if uploaded is not None:
    try:
        df = pd.read_csv(uploaded)
    except Exception as e:
        st.error(f"Could not read CSV: {e}")
        st.stop()

    st.subheader("Preview: Shopify Export")
    st.dataframe(df.head(20), use_container_width=True)

    required_cols = ["Handle","Title","Vendor","Body (HTML)","Variant SKU","Variant Price","Image Src","Option1 Name","Option2 Name","Option1 Value","Option2 Value","Variant Barcode"]
    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        st.warning(f"Your CSV is missing expected columns: {missing}. The app will still try to proceed.")

    if st.button("Generate Amazon Feed"):
        out_df = transform_shopify_to_amazon(
            df=df,
            brand_fallback=brand_fallback,
            default_price=default_price,
            default_quantity=default_qty,
            feed_product_type=feed_product_type,
            external_id_type=external_id_type_val,
            item_type_keyword_fallback=item_type_keyword_fallback,
        )
        st.success("Feed generated! Review below, then download.")
        st.dataframe(out_df.head(50), use_container_width=True)

        # Download as CSV
        csv_bytes = out_df.to_csv(index=False).encode("utf-8")
        st.download_button("Download Amazon Feed CSV", data=csv_bytes, file_name="amazon_feed.csv", mime="text/csv")
else:
    st.info("Upload your Shopify export CSV to begin.")
