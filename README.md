
# Shopify → Amazon Feed Builder

A lightweight Streamlit app that converts a Shopify product export CSV into an Amazon Clothing bulk upload feed with parent/child variation rows.

## Quick start
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Open the URL shown by Streamlit, upload your Shopify CSV, adjust defaults (brand, product type, ID type), and download the Amazon feed CSV.

## Notes
- Leave `external_product_id_type` blank if you use GTIN exemption; otherwise set `1` for UPC or `3` for EAN.
- The app guesses `item_type_keyword` from the product title (tshirt, polo_shirt, hooded_sweatshirt, etc.). You can change the fallback in the sidebar.
- Variation theme is auto-detected from Shopify `Option1/2 Name` (Size/Color).

## Extending
- Add more mappings in `converter.py` (e.g., material, care, fit, search terms).
- Hook to Amazon SP-API to submit feeds and fetch processing reports.
