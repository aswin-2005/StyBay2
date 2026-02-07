import random
# SCRAPING------------------------------------------------------------------------------------------------------------

BASE_URL = "https://www.myntra.com/"

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
]

ACCEPT_LANGS = [
    "en-IN,en;q=0.9",
    "en-US,en;q=0.9",
    "en-GB,en;q=0.8",
]

SLEEP_RANGE = (0.5, 1.0)       # seconds
TIMEOUT_RANGE = (8.0, 12.0)    # seconds

def user_agent():
    return random.choice(USER_AGENTS)

def accept_language():
    return random.choice(ACCEPT_LANGS)

def polite_delay():
    return random.uniform(*SLEEP_RANGE)

def random_timeout():
    return random.uniform(*TIMEOUT_RANGE)


# POSTPROCESSING -----------------------------------------------------------------------------------------------------
EXCLUDED_SEGMENTS = {
    "Home",
    "Beauty",
    "Genz"
}

EXCLUDED_CATEGORIES = {
    "Footwear",
    "Personal Care & Grooming",
    "Sunglasses & Frames",
    "Watches",
    "Gadgets",
    "Fashion Accessories",
    "Bags & Backpacks",
    "Luggages & Trolleys",
    "Belts, Scarves & More",
    "Watches & Wearables",
    "Beauty & Personal Care",
    "Jewellery",
    "Backpacks",
    "Handbags, Bags & Wallets",
    "Toys & Games",
    "Home & Bath",
    "Personal Care",
    "Kids Accessories",
    "Accessories",
    "Beauty & Grooming",
    "Men's Footwear",
    "Women's Footwear",
    "Brands",
    "Age",
    "Infants"
}

EXCLUDED_SUBCATEGORIES = {
    "Value Packs",
    "Sports Equipment",
    "Sports Accessories",
    "Footwear",
    "Rain Jackets"
}
