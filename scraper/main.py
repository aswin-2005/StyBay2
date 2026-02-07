from scraper.myntra import scrape_product_catalog, scrape_pdp, scrape_collections
from scraper.postprocessing import extract_catalog, extract_pdp_data, generate_embeddings_text
from scraper.embeddings import text_to_clip_embedding
from utils.helpers import dump_to_json
from scraper.config import BASE_URL
import json
import os
import re
import traceback
import time
import numpy as np

def acquire_catalog(file_path = "scraper/data/catalog.json"):
    data = scrape_product_catalog(BASE_URL)
    catalog = extract_catalog(data)
    dump_to_json(catalog, file_path)

def acquire_pdp(url, file_path = "scraper/data/pdp.json", save_to_file = True):
    data = scrape_pdp(url)
    clean = extract_pdp_data(data)
    if save_to_file:
        dump_to_json(data, "debug/pdp_raw.json")
        dump_to_json(clean, file_path)
    return clean

def acquire_collections(url, rows, offset, file_path = "scraper/data/collections.json", save_to_file = False):
    data = scrape_collections(BASE_URL+url, rows, offset)
    urls = [BASE_URL+i['landingPageUrl'] for i in data]
    pdp_data = []
    for url in urls:
        pdp_data.append(acquire_pdp(url, save_to_file = False))
    if save_to_file:
        dump_to_json(data, file_path)
    return pdp_data


def scrape_all(
    segments_included=("Men", "Women", "Kids"),
    per_collection_items=100,
    meta_output_dir="data/meta",
    vector_output_dir="data/vectors",
):
    def slug(s):
        return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")
    os.makedirs(meta_output_dir, exist_ok=True)
    os.makedirs(vector_output_dir, exist_ok=True)
    try:
        with open("scraper/data/catalog.json") as f:
            catalog = json.load(f)
    except Exception as e:
        raise RuntimeError(f"Failed to load catalog.json: {e}")
    collections = []
    for segment_block in catalog:
        if segment_block.get("segment") not in segments_included:
            continue
        segment = segment_block["segment"]
        for category in segment_block.get("categories", []):
            category_name = category.get("category")
            for sub in category.get("subcategories", []):
                if not sub.get("url"):
                    continue
                collections.append({
                    "segment": segment,
                    "category": category_name,
                    "collection": sub.get("item"),
                    "url": sub["url"]
                })
    for c in collections:
        time_start = time.time()
        base_name = f"{slug(c['segment'])}_{slug(c['category'])}_{slug(c['collection'])}"
        meta_path = f"{meta_output_dir}/{base_name}.json"
        print(f"\n=== Processing {c['segment']} | {c['category']} | {c['collection']} ===")
        offset = 0
        collections_data = []
        while offset < per_collection_items:
            rows = min(100, per_collection_items - offset)
            try:
                print(f"Scraping offset={offset}, rows={rows}")
                batch = acquire_collections(
                    c["url"], rows, offset, save_to_file=False
                )
                if not batch:
                    print("No data returned, stopping early.")
                    break
                collections_data.extend(batch)
            except Exception as e:
                print(f"[WARN] Failed collection fetch at offset {offset}: {e}")
                traceback.print_exc()
                break
            offset += rows
        if not collections_data:
            print("[WARN] No items collected, skipping collection.")
            continue
        try:
            with open(meta_path, "w", encoding="utf-8") as f:
                json.dump(collections_data, f, ensure_ascii=False)
        except Exception as e:
            print(f"[ERROR] Failed to write metadata {meta_path}: {e}")
            continue
        for item in collections_data:
            myntra_id = item.get("myntraId")
            if not myntra_id:
                print("[WARN] Missing myntraId, skipping item.")
                continue
            try:
                text = generate_embeddings_text(item)
                if not text:
                    print(f"[WARN] Empty text for {myntra_id}, skipping.")
                    continue
                vec = text_to_clip_embedding(text)
                vec_path = f"{vector_output_dir}/{base_name}_{myntra_id}.npy"
                np.save(vec_path, vec)
            except Exception as e:
                print(f"[WARN] Embedding failed for {myntra_id}: {e}")
                traceback.print_exc()
                continue
        time_end = time.time()
        print(f"Time taken for {c['segment']} | {c['category']} | {c['collection']}: {time_end - time_start}")