from scraper.main import acquire_catalog, acquire_pdp, acquire_collections
import time
from scraper.postprocessing import extract_pdp_data
from utils.helpers import dump_to_json
from scraper.main import scrape_all

PDP_TEST_URL = "https://www.myntra.com/lounge-tshirts/levis/levis-men-soft-pure-cotton-round-neck-half-sleeve-tshirt/12027436/buy"
COLLECTIONS_TEST_URL = "https://www.myntra.com/men-tshirts"



# if __name__ == "__main__":
#     clock_start = time.time()

#     # acquire_catalog()
#     data = acquire_pdp(PDP_TEST_URL, f"debug/pdp_{time.time()}.json")
#     dump_to_json(data, f"debug/pdp_extracted_{time.time()}.json")
#     # acquire_collections(COLLECTIONS_TEST_URL, 100, 0, f"debug/collections_{time.time()}.json")

#     clock_end = time.time()
#     print("Time of exec. : ", clock_end-clock_start)



if __name__ == "__main__":
    scrape_all()