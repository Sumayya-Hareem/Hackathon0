"""
AI Employee - API Client
Generic API client wrapper for external API calls
"""

import requests
import time
from typing import Dict, Any, Optional
from enum import Enum

from config import settings, logger


class HTTPMethod(Enum):
    """HTTP method enumeration"""
    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    DELETE = "DELETE"
    PATCH = "PATCH"


class APIClient:
    """
    Generic API client with retry logic and error handling
    """

    def __init__(
        self,
        base_url: str,
        api_key: Optional[str] = None,
        timeout: int = None,
        max_retries: int = None
    ):
        """
        Initialize API client

        Args:
            base_url: Base URL for API
            api_key: API key for authentication
            timeout: Request timeout in seconds
            max_retries: Maximum number of retries
        """
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.timeout = timeout or settings.API_TIMEOUT
        self.max_retries = max_retries or settings.MAX_RETRIES
        self.session = requests.Session()

        # Set default headers
        self.session.headers.update({
            'User-Agent': 'AI-Employee/1.0',
            'Content-Type': 'application/json'
        })

        if api_key:
            self.session.headers.update({
                'Authorization': f'Bearer {api_key}'
            })

        logger.info(f"API client initialized: {base_url}")

    def request(
        self,
        method: HTTPMethod,
        endpoint: str,
        data: Optional[Dict] = None,
        params: Optional[Dict] = None,
        headers: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Make API request with retry logic

        Args:
            method: HTTP method
            endpoint: API endpoint
            data: Request body data
            params: Query parameters
            headers: Additional headers

        Returns:
            Response data as dictionary
        """
        url = f"{self.base_url}/{endpoint.lstrip('/')}"

        # Merge headers
        request_headers = self.session.headers.copy()
        if headers:
            request_headers.update(headers)

        # Retry logic
        for attempt in range(self.max_retries):
            try:
                logger.debug(f"API request: {method.value} {url} (attempt {attempt + 1})")

                response = self.session.request(
                    method=method.value,
                    url=url,
                    json=data,
                    params=params,
                    headers=request_headers,
                    timeout=self.timeout
                )

                # Check response status
                response.raise_for_status()

                # Parse JSON response
                result = response.json() if response.content else {}

                logger.info(f"API request successful: {method.value} {endpoint}")
                return {
                    "success": True,
                    "status_code": response.status_code,
                    "data": result
                }

            except requests.exceptions.HTTPError as e:
                logger.error(f"HTTP error: {e}")

                # Don't retry on client errors (4xx)
                if 400 <= e.response.status_code < 500:
                    return {
                        "success": False,
                        "error": str(e),
                        "status_code": e.response.status_code
                    }

                # Retry on server errors (5xx)
                if attempt < self.max_retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                    continue

                return {
                    "success": False,
                    "error": str(e),
                    "status_code": e.response.status_code
                }

            except requests.exceptions.Timeout as e:
                logger.error(f"Request timeout: {e}")

                if attempt < self.max_retries - 1:
                    time.sleep(2 ** attempt)
                    continue

                return {
                    "success": False,
                    "error": "Request timeout"
                }

            except requests.exceptions.RequestException as e:
                logger.error(f"Request error: {e}")

                if attempt < self.max_retries - 1:
                    time.sleep(2 ** attempt)
                    continue

                return {
                    "success": False,
                    "error": str(e)
                }

        return {
            "success": False,
            "error": f"Max retries ({self.max_retries}) exceeded"
        }

    def get(self, endpoint: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        """GET request"""
        return self.request(HTTPMethod.GET, endpoint, params=params)

    def post(self, endpoint: str, data: Optional[Dict] = None) -> Dict[str, Any]:
        """POST request"""
        return self.request(HTTPMethod.POST, endpoint, data=data)

    def put(self, endpoint: str, data: Optional[Dict] = None) -> Dict[str, Any]:
        """PUT request"""
        return self.request(HTTPMethod.PUT, endpoint, data=data)

    def delete(self, endpoint: str) -> Dict[str, Any]:
        """DELETE request"""
        return self.request(HTTPMethod.DELETE, endpoint)

    def patch(self, endpoint: str, data: Optional[Dict] = None) -> Dict[str, Any]:
        """PATCH request"""
        return self.request(HTTPMethod.PATCH, endpoint, data=data)


if __name__ == "__main__":
    # Test API client
    print("Testing API Client...")
    print("=" * 60)

    # Create client (using a public test API)
    client = APIClient(
        base_url="https://jsonplaceholder.typicode.com",
        timeout=10,
        max_retries=3
    )

    # Test GET request
    print("\n[1] Testing GET request...")
    result = client.get("/posts/1")
    if result["success"]:
        print(f"  [OK] Status: {result['status_code']}")
        print(f"  Title: {result['data'].get('title', 'N/A')[:50]}...")
    else:
        print(f"  [ERROR] {result.get('error')}")

    # Test POST request
    print("\n[2] Testing POST request...")
    result = client.post("/posts", data={
        "title": "Test Post",
        "body": "This is a test",
        "userId": 1
    })
    if result["success"]:
        print(f"  [OK] Status: {result['status_code']}")
        print(f"  Created ID: {result['data'].get('id')}")
    else:
        print(f"  [ERROR] {result.get('error')}")

    # Test error handling (invalid endpoint)
    print("\n[3] Testing error handling...")
    result = client.get("/invalid-endpoint-12345")
    if not result["success"]:
        print(f"  [OK] Error handled: {result.get('error')}")
    else:
        print(f"  [UNEXPECTED] Request succeeded")

    print("\n" + "=" * 60)
    print("[OK] API Client test complete")
