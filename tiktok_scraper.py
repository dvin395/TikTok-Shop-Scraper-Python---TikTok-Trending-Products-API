"""
TikTok Shop (RapidAPI) — minimal Python client.

Uses the TikTok Shop Trending Products Data API on RapidAPI:
  https://rapidapi.com/waqartech22/api/tiktok-shop-trending-products-data-api

Tiers (typical on RapidAPI; confirm on the listing):
  - Basic: includes a free quota (e.g. ~50 requests) for entry-level endpoints
           such as single-product detail.
  - Pro: required for search and heavier usage — upgrade if you get HTTP 403.
"""

from __future__ import annotations

import json
from typing import Any

import requests


class TikTokShopScraper:
    """
    Thin wrapper around the TikTok Shop Trending Products Data API on RapidAPI.

    Endpoints used:
      - GET /products/trending — trending products by country/time window
      - GET /products/detail  — Basic-tier friendly (product by id)
      - GET /products/search  — Pro-tier (keyword search)
    """

    HOST = "tiktok-shop-trending-products-data-api.p.rapidapi.com"
    BASE_URL = f"https://{HOST}"

    def __init__(self, api_key: str, *, timeout: int = 30) -> None:
        """
        :param api_key: Your RapidAPI key (same value as X-RapidAPI-Key).
        :param timeout: Per-request timeout in seconds.
        """
        self._timeout = timeout
        self.api_key = api_key
        self.headers = {
            "Content-Type": "application/json",
            "X-RapidAPI-Key": api_key,
            "X-RapidAPI-Host": self.HOST,
        }

    def _get(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        """GET JSON and return parsed dict; handles 403 with a upgrade hint."""
        url = f"{self.BASE_URL}{path}"
        response = requests.get(
            url,
            headers=self.headers,
            params=params or {},
            timeout=self._timeout,
        )

        if response.status_code == 403:
            print(
                "HTTP 403 Forbidden — your RapidAPI key may lack access to this "
                "endpoint or your plan quota expired.\n"
                "  • Product detail is typically on the Basic tier (includes a small "
                "free allowance).\n"
                "  • Product SEARCH usually requires the Pro tier — upgrade on RapidAPI.\n"
                "Subscribe / upgrade here:\n"
                "  https://rapidapi.com/waqartech22/api/tiktok-shop-trending-products-data-api"
            )

        response.raise_for_status()

        # API should return JSON; if not, surface the body for debugging.
        try:
            return response.json()
        except json.JSONDecodeError:
            raise ValueError(
                "Expected JSON from API but could not decode response body. "
                f"Status={response.status_code}, body[:500]={response.text[:500]!r}"
            ) from None

    def get_trending_products(
        self,
        *,
        days: int = 7,
        per_page: int = 10,
        country_code: str = "US",
    ) -> dict[str, Any]:
        """
        Fetch trending TikTok Shop products.

        GET /products/trending

        :param days: Time window for trending products, e.g. 7.
        :param per_page: Number of products to return per page.
        :param country_code: TikTok Shop country code, e.g. "US".
        """
        return self._get(
            "/products/trending",
            params={
                "days": days,
                "per_page": per_page,
                "country_code": country_code,
            },
        )

    def get_product_details(self, product_id: str) -> dict[str, Any]:
        """
        Basic-tier endpoint: fetch details for a single product.

        GET /products/detail

        :param product_id: TikTok Shop product identifier (string as returned by the platform/API).
        """
        return self._get("/products/detail", params={"product_id": product_id})

    def search_products(self, keyword: str, page: int = 1) -> dict[str, Any]:
        """
        Pro-tier endpoint: search products by keyword.

        GET /products/search

        :param keyword: Search query.
        :param page: Page number (1-based unless the API docs say otherwise).
        """
        return self._get(
            "/products/search",
            params={"keyword": keyword, "page": page},
        )


if __name__ == "__main__":
    # Example usage — paste your real key to try locally.
    # Basic tier: ~50 free requests on RapidAPI is common for starter endpoints;
    # searching products requires Pro on most listings — upgrade if you see 403.
    API_KEY = "YOUR_RAPIDAPI_KEY_HERE"

    # scraper = TikTokShopScraper(api_key=API_KEY)
    #
    # # Trending products — uses the same RapidAPI host as all other endpoints
    # trending = scraper.get_trending_products(days=7, per_page=10, country_code="US")
    # print(json.dumps(trending, indent=2))
    #
    # # Basic tier — single product details
    # detail = scraper.get_product_details("REPLACE_WITH_REAL_PRODUCT_ID")
    # print(json.dumps(detail, indent=2))
    #
    # # Pro tier — search (uncomment after upgrading on RapidAPI)
    # results = scraper.search_products("skincare", page=1)
    # print(json.dumps(results, indent=2))

    print(
        "Uncomment the example calls above after setting API_KEY.\n"
        "Get a key: "
        "https://rapidapi.com/waqartech22/api/tiktok-shop-trending-products-data-api"
    )
