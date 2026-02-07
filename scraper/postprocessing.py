from scraper.config import EXCLUDED_CATEGORIES, EXCLUDED_SEGMENTS, EXCLUDED_SUBCATEGORIES
import re
from bs4 import BeautifulSoup
import uuid
import time
from decimal import Decimal


def extract_catalog(data):
    catalog = []
    for seg in data.get("children", []):
        segment = seg["props"]["title"]
        segment_url = seg["props"]["url"]
        categories = []
        for cat in seg.get("children", []):
            category = cat["props"]["title"]
            category_url = cat["props"]["url"]
            subcategories = [
                {
                    "item": sub["props"]["title"],
                    "url": sub["props"]["url"]
                }
                for sub in cat.get("children", [])
            ]
            categories.append({
                "category": category,
                "url": category_url,
                "subcategories": subcategories
            })
        catalog.append({
            "segment": segment,
            "url": segment_url,
            "categories": categories
        })
    return sanitize_catalog(catalog)

def sanitize_catalog(catalog):
    sanitized = []
    for segment in catalog:
        if segment["segment"] in EXCLUDED_SEGMENTS:
            continue
        cleaned_categories = []
        for category in segment.get("categories", []):
            if category["category"] in EXCLUDED_CATEGORIES:
                continue
            cleaned_subcategories = [
                sub for sub in category.get("subcategories", [])
                if sub["item"] not in EXCLUDED_SUBCATEGORIES
            ]
            if not cleaned_subcategories:
                continue
            cleaned_categories.append({
                "category": category["category"],
                "url": category["url"],
                "count": len(cleaned_subcategories),
                "subcategories": cleaned_subcategories
            })
        if not cleaned_categories:
            continue
        sanitized.append({
            "segment": segment["segment"],
            "url": segment["url"],
            "count": len(cleaned_categories),
            "total_count": sum(c["count"] for c in cleaned_categories),
            "categories": cleaned_categories
        })
    return sanitized

def write_catalog_to_text(catalog, filepath):
    with open(filepath, "w", encoding="utf-8") as f:
        for segment in catalog:
            f.write(
                f"{segment.get('segment')}\n"
            )
            for category in segment.get("categories", []):
                f.write(
                    f"  {category.get('category')}\n"
                )
                for sub in category.get("subcategories", []):
                    f.write(
                        f"    {sub.get('item')}\n"
                    )
            f.write("\n")

def clean_html(html: str) -> str:
    if not html or not isinstance(html, str):
        return ""
    soup = BeautifulSoup(html, "lxml")
    for li in soup.find_all("li"):
        li.insert_before("• ")
        li.insert_after("\n")
    for br in soup.find_all("br"):
        br.replace_with("\n")
    text = soup.get_text(separator=" ")
    text = re.sub(r"\s+", " ", text).strip()
    return text

def normalize_for_json(obj):
    if isinstance(obj, Decimal):
        return float(obj)
    if isinstance(obj, dict):
        return {k: normalize_for_json(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [normalize_for_json(v) for v in obj]
    return obj


def extract_pdp_data(pdp: dict, batch_id: uuid.UUID = None) -> dict:
    def safe_get(d, *keys, default=None):
        for k in keys:
            if not isinstance(d, dict) or k not in d:
                return default
            d = d[k]
        return d

    clean = {}

    clean["name"] = pdp.get("name")
    clean["mrp"] = pdp.get("mrp")
    clean["myntraId"] = pdp.get("id")
    clean["manufacturer"] = pdp.get("manufacturer")
    clean["baseColour"] = pdp.get("baseColour")
    clean["landingPageUrl"] = pdp.get("landingPageUrl")

    clean["colourNames"] = [
        c.get("label")
        for c in (pdp.get("colours") or [])
        if isinstance(c, dict)
    ]

    clean["colours"] = [
        {
            "myntraId": c.get("styleId"),
            "label": c.get("label"),
            "url": c.get("url"),
            "image": c.get("image"),
        }
        for c in (pdp.get("colours") or [])
        if isinstance(c, dict)
    ]

    clean["media"] = {
        "images": [
            img.get("imageURL") or img.get("secureSrc") or img.get("src")
            for album in (pdp.get("media", {}).get("albums") or [])
            for img in (album.get("images") or [])
            if isinstance(img, dict)
        ]
    }

    analytics = pdp.get("analytics") or {}
    clean["analytics"] = {
        "articleType": analytics.get("articleType"),
        "gender": analytics.get("gender"),
        "brand": analytics.get("brand"),
        "subCategory": analytics.get("subCategory"),
        "masterCategory": analytics.get("masterCategory"),
    }

    clean["productDetails"] = [
        {
            "title": d.get("title"),
            "description": clean_html(d.get("description")),
        }
        for d in (pdp.get("productDetails") or [])
        if isinstance(d, dict)
    ]

    clean["articleAttributes"] = [
        {"name": k, "value": v}
        for k, v in (pdp.get("articleAttributes") or {}).items()
    ]

    ratings = pdp.get("ratings") or {}
    clean["rating"] = ratings.get("averageRating")
    clean["ratingCount"] = ratings.get("totalCount")

    clean["season"] = safe_get(pdp, "catalogAttributes", "season")

    clean["descriptors"] = [
        {
            "title": d.get("title"),
            "description": clean_html(d.get("description")),
        }
        for d in (pdp.get("descriptors") or [])
        if isinstance(d, dict)
    ]

    flags = pdp.get("flags") or {}
    clean["flags"] = {
        "outOfStock": flags.get("outOfStock"),
        "exchangeable": flags.get("isExchangeable"),
        "returnable": flags.get("isReturnable"),
        "openBoxPickup": flags.get("openBoxPickupEnabled"),
        "tryAndBuy": flags.get("tryAndBuyEnabled"),
        "cod": flags.get("codEnabled"),
    }

    clean["sizes"] = [
        {
            "label": s.get("label"),
            "measurements": [
                {"name": m.get("name"), "value": m.get("value")}
                for m in (s.get("measurements") or [])
                if isinstance(m, dict)
            ],
        }
        for s in (pdp.get("sizes") or [])
        if isinstance(s, dict)
    ]

    clean["discounts"] = [
        {
            "discountPercent": d.get("discountPercent"),
            "timerStart": d.get("timerStart"),
            "timerEnd": d.get("timerEnd"),
        }
        for d in (pdp.get("discounts") or [])
        if isinstance(d, dict)
    ]

    clean["price"] = {
        "discountedPrice": safe_get(pdp, "price", "discounted")
    }

    clean["inventoryDetails"] = {
        "productId": f"myntra_{uuid.uuid4()}",
        "scrapeTime": time.time(),
        "batchId": batch_id,
        "lastRefresh": time.time(),
    }

    return normalize_for_json(clean)

def generate_embeddings_text(data: dict) -> str:
    sections = []
    header = []
    if data.get("name"):
        header.append(data["name"])
    if data.get("baseColour"):
        header.append(f"Color: {data['baseColour']}")
    if data.get("season"):
        header.append(f"Season: {data['season']}")
    if header:
        sections.append("\n".join(header))
    attrs = []
    for attr in data.get("articleAttributes") or []:
        if isinstance(attr, dict):
            name = attr.get("name")
            value = attr.get("value")
            if name and value:
                attrs.append(f"{name}: {value}")
    if attrs:
        sections.append("Attributes:\n" + "\n".join(attrs))
    desc_blocks = []
    for d in data.get("descriptors", []):
        if isinstance(d, dict) and d.get("description"):
            desc_blocks.append(d["description"])
    if desc_blocks:
        sections.append("Description:\n" + "\n".join(desc_blocks))
    details = []
    for d in data.get("productDetails", []):
        if isinstance(d, dict) and d.get("description"):
            details.append(d["description"])
    if details:
        sections.append("Additional Details:\n" + "\n".join(details))
    text = "\n\n".join(sections)
    return text