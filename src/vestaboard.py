"""Vestaboard API client for cloud and local APIs."""

import os
from typing import Any, Optional

import httpx


class VestaboardError(Exception):
    """Base exception for Vestaboard API errors."""

    pass


class CloudClient:
    """Client for Vestaboard Cloud API."""

    BASE_URL = "https://cloud.vestaboard.com"
    FORMAT_URL = "https://vbml.vestaboard.com/format"

    def __init__(self, api_token: Optional[str] = None):
        """Initialize cloud client.

        Args:
            api_token: Cloud API token (X-Vestaboard-Token). If None, loads from
                      VESTABOARD_CLOUD_TOKEN env var.
        """
        self.api_token = api_token or os.getenv("VESTABOARD_CLOUD_TOKEN")
        if not self.api_token:
            raise VestaboardError(
                "Cloud API token not found. Set VESTABOARD_CLOUD_TOKEN or pass api_token."
            )

    async def read_message(self) -> dict[str, Any]:
        """Read the currently displayed message.

        Returns:
            dict with message information including 'text' and 'characters'
        """
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                self.BASE_URL,
                headers={  # type: ignore[arg-type]
                    "X-Vestaboard-Token": self.api_token,
                    "Content-Type": "application/json",
                },
            )
            response.raise_for_status()
            return response.json()  # type: ignore

    async def send_message(
        self,
        text: Optional[str] = None,
        characters: Optional[list[Any]] = None,
        override: bool = False,
    ) -> dict[str, Any]:
        """Send a message to the Vestaboard.

        Args:
            text: Text message to send (will be converted to character codes)
            characters: Character code array (list of lists). If both text and
                       characters provided, characters takes precedence.
            override: If True, send message even during quiet hours

        Returns:
            dict with response information

        Raises:
            VestaboardError: If neither text nor characters provided
        """
        if not text and not characters:
            raise VestaboardError("Either text or characters must be provided")

        payload: dict = {}
        if characters:
            payload["characters"] = characters
        else:
            payload["text"] = text

        if override:
            payload["override"] = True

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                self.BASE_URL,
                headers={  # type: ignore[arg-type]
                    "X-Vestaboard-Token": self.api_token,
                    "Content-Type": "application/json",
                },
                json=payload,
            )
            response.raise_for_status()
            return response.json()  # type: ignore

    async def get_transition(self) -> dict[str, Any]:
        """Get current transition settings (Flagship/Note devices only).

        Returns:
            dict with transition settings
        """
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                f"{self.BASE_URL}/transition",
                headers={  # type: ignore[arg-type]
                    "X-Vestaboard-Token": self.api_token,
                    "Content-Type": "application/json",
                },
            )
            response.raise_for_status()
            return response.json()  # type: ignore

    async def set_transition(self, transition: str, speed: str = "gentle") -> dict[str, Any]:
        """Set transition effects.

        Args:
            transition: Transition type (classic, wave, drift, or curtain)
            speed: Animation speed (gentle or fast)

        Returns:
            dict with response information
        """
        valid_transitions = ["classic", "wave", "drift", "curtain"]
        if transition not in valid_transitions:
            raise VestaboardError(
                f"Invalid transition: {transition}. " f"Must be one of {valid_transitions}"
            )

        valid_speeds = ["gentle", "fast"]
        if speed not in valid_speeds:
            raise VestaboardError(f"Invalid speed: {speed}. Must be one of {valid_speeds}")

        payload = {"transition": transition, "transitionSpeed": speed}

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.put(
                f"{self.BASE_URL}/transition",
                headers={  # type: ignore[arg-type]
                    "X-Vestaboard-Token": self.api_token,
                    "Content-Type": "application/json",
                },
                json=payload,
            )
            response.raise_for_status()
            return response.json()  # type: ignore

    async def format_message(self, text: str) -> dict[str, Any]:
        """Convert text to Vestaboard character codes.

        Args:
            text: Text to convert

        Returns:
            dict with 'message' and 'characters' fields
        """
        payload = {"message": text}

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                self.FORMAT_URL,
                headers={"Content-Type": "application/json"},  # type: ignore[arg-type]
                json=payload,
            )
            response.raise_for_status()
            return response.json()  # type: ignore


class LocalClient:
    """Client for Vestaboard Local API."""

    def __init__(
        self,
        host: str = "vestaboard.local",
        port: int = 7000,
        api_key: Optional[str] = None,
        enablement_token: Optional[str] = None,
    ):
        """Initialize local client.

        Args:
            host: Vestaboard hostname (default: vestaboard.local)
            port: API port (default: 7000)
            api_key: Local API key (X-Vestaboard-Local-Api-Key). If None,
                    loads from VESTABOARD_LOCAL_API_KEY env var.
            enablement_token: Enablement token for activating API.
                             If None, loads from VESTABOARD_LOCAL_ENABLEMENT_TOKEN
                             env var.
        """
        self.host = host
        self.port = port
        self.base_url = f"http://{host}:{port}/local-api"

        self.api_key = api_key or os.getenv("VESTABOARD_LOCAL_API_KEY")
        self.enablement_token = enablement_token or os.getenv("VESTABOARD_LOCAL_ENABLEMENT_TOKEN")

    async def enable_api(self) -> dict[str, Any]:
        """Enable Local API using enablement token.

        Returns:
            dict with API key and status information

        Raises:
            VestaboardError: If enablement token not available
        """
        if not self.enablement_token:
            raise VestaboardError(
                "Enablement token not found. Set VESTABOARD_LOCAL_ENABLEMENT_TOKEN "
                "or pass enablement_token."
            )

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{self.base_url}/enablement",
                headers={  # type: ignore[arg-type]
                    "X-Vestaboard-Local-Api-Enablement-Token": self.enablement_token,
                    "Content-Type": "application/json",
                },
            )
            response.raise_for_status()
            result = response.json()
            # Store the API key for future requests
            if "apiKey" in result:
                self.api_key = result["apiKey"]
            return result

    async def send_message(
        self,
        characters: list[Any],
        strategy: Optional[str] = None,
        step_interval_ms: Optional[int] = None,
        step_size: Optional[int] = None,
    ) -> dict[str, Any]:
        """Send a message to the local Vestaboard.

        Args:
            characters: Character code array (list of 6 arrays, each with up to 22 codes)
            strategy: Animation type (column, reverse-column, edges-to-center, row,
                     diagonal, random). If None, displays immediately.
            step_interval_ms: Delay between animation steps (ms)
            step_size: Number of updates per step

        Returns:
            dict with response information

        Raises:
            VestaboardError: If API key not available
        """
        if not self.api_key:
            raise VestaboardError(
                "API key not found. Enable the API first or set " "VESTABOARD_LOCAL_API_KEY."
            )

        payload: dict = {"characters": characters}
        if strategy:
            payload["strategy"] = strategy
        if step_interval_ms:
            payload["step_interval_ms"] = step_interval_ms
        if step_size:
            payload["step_size"] = step_size

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{self.base_url}/message",
                headers={  # type: ignore[arg-type]
                    "X-Vestaboard-Local-Api-Key": self.api_key,
                    "Content-Type": "application/json",
                },
                json=payload,
            )
            response.raise_for_status()
            # Device returns 201 with empty body on success
            if response.content:
                return response.json()  # type: ignore
            return {"status": "success", "statusCode": response.status_code}

    async def read_message(self) -> dict[str, Any]:
        """Read the currently displayed message on the local Vestaboard.

        Returns:
            dict with current message information

        Raises:
            VestaboardError: If API key not available
        """
        if not self.api_key:
            raise VestaboardError(
                "API key not found. Enable the API first or set " "VESTABOARD_LOCAL_API_KEY."
            )

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                f"{self.base_url}/message",
                headers={  # type: ignore[arg-type]
                    "X-Vestaboard-Local-Api-Key": self.api_key,
                    "Content-Type": "application/json",
                },
            )
            response.raise_for_status()
            return response.json()  # type: ignore


class VestaboardManager:
    """Manager for both cloud and local Vestaboard APIs."""

    def __init__(
        self,
        cloud_token: Optional[str] = None,
        local_api_key: Optional[str] = None,
        local_enablement_token: Optional[str] = None,
        local_host: Optional[str] = None,
        local_port: Optional[int] = None,
    ):
        """Initialize Vestaboard manager.

        Args:
            cloud_token: Cloud API token
            local_api_key: Local API key
            local_enablement_token: Local enablement token
            local_host: Local API hostname (defaults to VESTABOARD_LOCAL_HOST or vestaboard.local)
            local_port: Local API port (defaults to VESTABOARD_LOCAL_PORT or 7000)
        """
        self._cloud_client: Optional[CloudClient] = None
        self._local_client: LocalClient

        # Try to initialize cloud client if token available
        if cloud_token or os.getenv("VESTABOARD_CLOUD_TOKEN"):
            try:
                self._cloud_client = CloudClient(cloud_token)
            except VestaboardError:
                pass

        # Load local config from env vars if not provided
        final_host = local_host or os.getenv("VESTABOARD_LOCAL_HOST", "vestaboard.local")
        final_port = local_port or int(os.getenv("VESTABOARD_LOCAL_PORT", "7000"))

        # Always initialize local client
        self._local_client = LocalClient(
            host=final_host,
            port=final_port,
            api_key=local_api_key,
            enablement_token=local_enablement_token,
        )

    @property
    def cloud(self) -> Optional[CloudClient]:
        """Get cloud client if available."""
        return self._cloud_client

    @property
    def local(self) -> LocalClient:
        """Get local client."""
        return self._local_client

    def has_cloud(self) -> bool:
        """Check if cloud client is available."""
        return self._cloud_client is not None

    def has_local(self) -> bool:
        """Check if local client is configured."""
        return self._local_client is not None
