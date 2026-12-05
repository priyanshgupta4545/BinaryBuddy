from typing import Any, Dict, List, Optional
import requests

DUMMYJSON_PRODUCTS_URL = "https://dummyjson.com/products"


def fetch_dummyjson_products(limit: int = 20) -> List[Dict[str, Any]]:
    try:
        response = requests.get(
            DUMMYJSON_PRODUCTS_URL,
            params={"limit": limit},
            timeout=10,
        )
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException as exc:
        raise RuntimeError(f"Failed to fetch products from DummyJSON: {exc}") from exc
    except ValueError as exc:
        raise RuntimeError("DummyJSON returned invalid JSON data.") from exc

    raw_products = payload.get("products")
    if not isinstance(raw_products, list):
        raise RuntimeError("Unexpected response format from DummyJSON API.")

    products: List[Dict[str, Any]] = []
    for item in raw_products:
        products.append(
            {
                "id": int(item["id"]),
                "title": str(item["title"]),
                "price": float(item["price"]),
                "category": str(item["category"]),
                "rating": float(item["rating"]),
                "thumbnail": str(item.get("thumbnail", "")),
            }
        )
    return products


def binary_search_products(
    products: List[Dict[str, Any]],
    query: str,
    search_by: str = "id",
) -> Dict[str, Any]:
    clean_query = (query or "").strip()
    if not clean_query:
        raise ValueError("Please enter a product ID or name to search.")

    if search_by not in ("id", "name"):
        raise ValueError("search_by must be 'id' or 'name'.")

    if search_by == "id":
        try:
            target_id = int(clean_query)
        except ValueError as exc:
            raise ValueError("Product ID must be a whole number (e.g., 12).") from exc
        sorted_items = sorted(products, key=lambda p: p["id"])
    else:
        target_name = clean_query.lower()
        sorted_items = sorted(products, key=lambda p: p["title"].lower())

    low = 0
    high = len(sorted_items) - 1
    steps: List[Dict[str, Any]] = []
    found_product: Optional[Dict[str, Any]] = None
    found_index: Optional[int] = None

    iteration = 0
    while low <= high:
        iteration += 1
        mid = (low + high) // 2
        mid_item = sorted_items[mid]

        if search_by == "id":
            mid_val = mid_item["id"]
            if mid_val == target_id:
                comparison = f"{mid_val} == {target_id} (Found)"
                steps.append({
                    "iteration": iteration,
                    "low": low,
                    "high": high,
                    "mid": mid,
                    "mid_label": f"ID {mid_val} ({mid_item['title']})",
                    "comparison": comparison,
                })
                found_product = mid_item
                found_index = mid
                break
            elif target_id > mid_val:
                comparison = f"{target_id} > {mid_val} -> low = {mid + 1}"
                steps.append({
                    "iteration": iteration,
                    "low": low,
                    "high": high,
                    "mid": mid,
                    "mid_label": f"ID {mid_val} ({mid_item['title']})",
                    "comparison": comparison,
                })
                low = mid + 1
            else:
                comparison = f"{target_id} < {mid_val} -> high = {mid - 1}"
                steps.append({
                    "iteration": iteration,
                    "low": low,
                    "high": high,
                    "mid": mid,
                    "mid_label": f"ID {mid_val} ({mid_item['title']})",
                    "comparison": comparison,
                })
                high = mid - 1
        else:
            mid_title = mid_item["title"]
            mid_lower = mid_title.lower()
            if mid_lower == target_name:
                comparison = f'"{mid_title}" matches "{clean_query}" (Found)'
                steps.append({
                    "iteration": iteration,
                    "low": low,
                    "high": high,
                    "mid": mid,
                    "mid_label": mid_title,
                    "comparison": comparison,
                })
                found_product = mid_item
                found_index = mid
                break
            elif target_name > mid_lower:
                comparison = f'"{clean_query}" > "{mid_title}" -> low = {mid + 1}'
                steps.append({
                    "iteration": iteration,
                    "low": low,
                    "high": high,
                    "mid": mid,
                    "mid_label": mid_title,
                    "comparison": comparison,
                })
                low = mid + 1
            else:
                comparison = f'"{clean_query}" < "{mid_title}" -> high = {mid - 1}'
                steps.append({
                    "iteration": iteration,
                    "low": low,
                    "high": high,
                    "mid": mid,
                    "mid_label": mid_title,
                    "comparison": comparison,
                })
                high = mid - 1

    return {
        "found": found_product is not None,
        "product": found_product,
        "found_index": found_index,
        "search_by": search_by,
        "query": clean_query,
        "inspected_count": len(steps),
        "total_items": len(sorted_items),
        "steps": steps,
    }
