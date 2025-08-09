
import re
import csv
from collections import defaultdict
from io import StringIO
import pandas as pd

def clean_html(raw_html: str) -> str:
    if pd.isna(raw_html):
        return ""
    text = re.sub(r"<.*?>", "", str(raw_html))
    text = re.sub(r"\s+", " ", text).strip()
    return text

def split_bullets(desc: str, max_points=5):
    if not desc:
        return [""] * max_points
    parts = re.split(r"[.!?]+", desc)
    bullets = [p.strip() for p in parts if p.strip()][:max_points]
    while len(bullets) < max_points:
        bullets.append("")
    return bullets

def decide_variation_theme(opt1_name: str, opt2_name: str):
    n1 = (opt1_name or "").lower()
    n2 = (opt2_name or "").lower()
    has_size = ("size" in n1) or ("size" in n2)
    has_color = any(x in n1 for x in ["color","colour"]) or any(x in n2 for x in ["color","colour"])
    if has_size and has_color:
        return "SizeColor", has_size, has_color
    if has_size:
        return "Size", has_size, has_color
    if has_color:
        return "Color", has_size, has_color
    return "", has_size, has_color

DEFAULT_ITEM_TYPE_BY_TITLE = [
    ("polo", "polo_shirt"),
    ("hoodie", "hooded_sweatshirt"),
    ("sweatshirt", "sweatshirt"),
    ("full sleeve", "tshirt"),
    ("long sleeve", "tshirt"),
    ("oversized", "tshirt"),
    ("tshirt", "tshirt"),
    ("t-shirt", "tshirt"),
]

def guess_item_type_keyword(title: str, fallback="tshirt"):
    t = (title or "").lower()
    for kw, itype in DEFAULT_ITEM_TYPE_BY_TITLE:
        if kw in t:
            return itype
    return fallback

FIELDNAMES = [
    "item_sku","external_product_id","external_product_id_type",
    "item_name","brand_name","feed_product_type","item_type","update_delete",
    "parent_child","parent_sku","relationship_type","variation_theme",
    "color_name","size_name","standard_price","quantity",
    "main_image_url","other_image_url1",
    "product_description","bullet_point1","bullet_point2","bullet_point3","bullet_point4","bullet_point5"
]

def transform_shopify_to_amazon(
    df: pd.DataFrame,
    brand_fallback: str = "",
    default_price: str = "",
    default_quantity: str = "0",
    feed_product_type: str = "shirt",
    external_id_type: str = "",
    item_type_keyword_fallback: str = "tshirt"
) -> pd.DataFrame:
    # Keep only variant rows with a SKU
    work = df[df["Variant SKU"].notna()].copy()

    # Group by Handle
    out_rows = []
    for handle, group in work.groupby("Handle"):
        first = group.iloc[0]

        title = (first.get("Title") or "").strip()
        vendor = (first.get("Vendor") or "").strip() or brand_fallback
        description = clean_html(first.get("Body (HTML)"))
        bullets = split_bullets(description, 5)
        image_src = (first.get("Image Src") or "").strip()

        opt1_name = (first.get("Option1 Name") or "").strip()
        opt2_name = (first.get("Option2 Name") or "").strip()
        variation_theme, has_size, has_color = decide_variation_theme(opt1_name, opt2_name)

        parent_sku = f"PARENT-{str(handle).upper().replace(' ','-')}"

        # Guess item_type_keyword from title
        item_type_keyword = guess_item_type_keyword(title, item_type_keyword_fallback)

        parent_row = {
            "item_sku": parent_sku,
            "external_product_id": "",
            "external_product_id_type": external_id_type,
            "item_name": title,
            "brand_name": vendor,
            "feed_product_type": feed_product_type,
            "item_type": item_type_keyword,
            "update_delete": "Update",
            "parent_child": "parent",
            "parent_sku": "",
            "relationship_type": "",
            "variation_theme": variation_theme,
            "color_name": "",
            "size_name": "",
            "standard_price": "",
            "quantity": "",
            "main_image_url": image_src,
            "other_image_url1": "",
            "product_description": description,
            "bullet_point1": bullets[0],
            "bullet_point2": bullets[1],
            "bullet_point3": bullets[2],
            "bullet_point4": bullets[3],
            "bullet_point5": bullets[4],
        }
        out_rows.append(parent_row)

        for _, v in group.iterrows():
            sku = (v.get("Variant SKU") or "").strip()
            price = (v.get("Variant Price") or "").strip() or default_price
            qty = default_quantity

            color_val, size_val = "", ""
            if has_size and has_color:
                if "size" in (opt1_name or "").lower():
                    size_val = str(v.get("Option1 Value") or "").strip()
                if "size" in (opt2_name or "").lower():
                    size_val = str(v.get("Option2 Value") or "").strip()
                if any(x in (opt1_name or "").lower() for x in ["color","colour"]):
                    color_val = str(v.get("Option1 Value") or "").strip()
                if any(x in (opt2_name or "").lower() for x in ["color","colour"]):
                    color_val = str(v.get("Option2 Value") or "").strip()
            elif has_size:
                if "size" in (opt1_name or "").lower():
                    size_val = str(v.get("Option1 Value") or "").strip()
                elif "size" in (opt2_name or "").lower():
                    size_val = str(v.get("Option2 Value") or "").strip()
            elif has_color:
                if any(x in (opt1_name or "").lower() for x in ["color","colour"]):
                    color_val = str(v.get("Option1 Value") or "").strip()
                elif any(x in (opt2_name or "").lower() for x in ["color","colour"]):
                    color_val = str(v.get("Option2 Value") or "").strip()
            else:
                size_val = str(v.get("Option1 Value") or "").strip()
                color_val = str(v.get("Option2 Value") or "").strip()

            child_row = {
                "item_sku": sku,
                "external_product_id": str(v.get("Variant Barcode") or "").strip(),
                "external_product_id_type": external_id_type,
                "item_name": title,
                "brand_name": vendor,
                "feed_product_type": feed_product_type,
                "item_type": item_type_keyword,
                "update_delete": "Update",
                "parent_child": "child",
                "parent_sku": parent_sku,
                "relationship_type": "variation",
                "variation_theme": variation_theme,
                "color_name": color_val,
                "size_name": size_val,
                "standard_price": price,
                "quantity": qty,
                "main_image_url": (str(v.get("Variant Image") or v.get("Image Src") or "").strip()),
                "other_image_url1": "",
                "product_description": description,
                "bullet_point1": bullets[0],
                "bullet_point2": bullets[1],
                "bullet_point3": bullets[2],
                "bullet_point4": bullets[3],
                "bullet_point5": bullets[4],
            }
            out_rows.append(child_row)

    out_df = pd.DataFrame(out_rows, columns=FIELDNAMES)
    return out_df
