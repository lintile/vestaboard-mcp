"""Tests for the Vestaboard MCP server."""

import os
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from src.server import app
from src.vestaboard import CloudClient, LocalClient, VestaboardError, VestaboardManager


class TestCloudClient:
    """Test CloudClient functionality."""

    def test_cloud_client_requires_token(self):
        """Test that CloudClient requires an API token."""
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(VestaboardError, match="Cloud API token not found"):
                CloudClient()

    def test_cloud_client_accepts_token_parameter(self):
        """Test CloudClient initialization with provided token."""
        client = CloudClient(api_token="test_token")
        assert client.api_token == "test_token"

    def test_cloud_client_loads_token_from_env(self):
        """Test CloudClient loads token from environment."""
        with patch.dict(os.environ, {"VESTABOARD_CLOUD_TOKEN": "env_token"}):
            client = CloudClient()
            assert client.api_token == "env_token"

    @pytest.mark.asyncio
    async def test_cloud_format_message(self):
        """Test format_message method."""
        client = CloudClient(api_token="test_token")

        mock_response = MagicMock()
        mock_response.json.return_value = {
            "message": "Hello",
            "characters": [[8, 5, 12, 12, 15, 0, 0]],
        }

        with patch("httpx.AsyncClient.post", new_callable=AsyncMock) as mock_post:
            mock_post.return_value = mock_response
            result = await client.format_message("Hello")

            assert result["message"] == "Hello"
            assert "characters" in result
            mock_post.assert_called_once()

    @pytest.mark.asyncio
    async def test_cloud_send_message_requires_content(self):
        """Test that send_message requires either text or characters."""
        client = CloudClient(api_token="test_token")

        with pytest.raises(VestaboardError, match="Either text or characters"):
            await client.send_message()

    @pytest.mark.asyncio
    async def test_cloud_set_transition_validates_type(self):
        """Test that set_transition validates transition type."""
        client = CloudClient(api_token="test_token")

        with pytest.raises(VestaboardError, match="Invalid transition"):
            await client.set_transition("invalid")

    @pytest.mark.asyncio
    async def test_cloud_set_transition_validates_speed(self):
        """Test that set_transition validates speed."""
        client = CloudClient(api_token="test_token")

        with pytest.raises(VestaboardError, match="Invalid speed"):
            await client.set_transition("wave", "slow")


class TestLocalClient:
    """Test LocalClient functionality."""

    def test_local_client_initialization(self):
        """Test LocalClient initialization with defaults."""
        client = LocalClient(api_key="test_key")
        assert client.host == "vestaboard.local"
        assert client.port == 7000
        assert client.api_key == "test_key"

    def test_local_client_custom_host_port(self):
        """Test LocalClient with custom host and port."""
        client = LocalClient(host="192.168.1.100", port=8000, api_key="test_key")
        assert client.host == "192.168.1.100"
        assert client.port == 8000
        assert client.base_url == "http://192.168.1.100:8000/local-api"

    def test_local_client_loads_api_key_from_env(self):
        """Test LocalClient loads API key from environment."""
        with patch.dict(os.environ, {"VESTABOARD_LOCAL_API_KEY": "env_key"}):
            client = LocalClient()
            assert client.api_key == "env_key"

    def test_local_client_loads_enablement_token_from_env(self):
        """Test LocalClient loads enablement token from environment."""
        with patch.dict(os.environ, {"VESTABOARD_LOCAL_ENABLEMENT_TOKEN": "env_token"}):
            client = LocalClient()
            assert client.enablement_token == "env_token"

    @pytest.mark.asyncio
    async def test_local_enable_api_requires_token(self):
        """Test that enable_api requires enablement token."""
        client = LocalClient()
        with pytest.raises(VestaboardError, match="Enablement token not found"):
            await client.enable_api()

    @pytest.mark.asyncio
    async def test_local_send_message_requires_api_key(self):
        """Test that send_message requires API key."""
        client = LocalClient()
        with pytest.raises(VestaboardError, match="API key not found"):
            await client.send_message([[0] * 22] * 6)

    @pytest.mark.asyncio
    async def test_local_read_message_requires_api_key(self):
        """Test that read_message requires API key."""
        client = LocalClient()
        with pytest.raises(VestaboardError, match="API key not found"):
            await client.read_message()


class TestVestaboardManager:
    """Test VestaboardManager functionality."""

    def test_manager_initialization_no_config(self):
        """Test manager initialization without configuration."""
        with patch.dict(os.environ, {}, clear=True):
            manager = VestaboardManager()
            assert manager.has_local()
            assert not manager.has_cloud()

    def test_manager_with_cloud_token(self):
        """Test manager with cloud token."""
        with patch.dict(os.environ, {"VESTABOARD_CLOUD_TOKEN": "test_token"}):
            manager = VestaboardManager()
            assert manager.has_cloud()
            assert manager.cloud is not None

    def test_manager_with_local_config(self):
        """Test manager with local configuration."""
        manager = VestaboardManager(local_api_key="test_key")
        assert manager.has_local()
        assert manager.local is not None
        assert manager.local.api_key == "test_key"


class TestMCPServer:
    """Test MCP server configuration."""

    def test_server_created(self):
        """Test that server is properly initialized."""
        assert app is not None
        assert app.name == "vestaboard-mcp"

    def test_vestaboard_manager_created(self):
        """Test that VestaboardManager is initialized."""
        from src.server import vb_manager

        assert vb_manager is not None
        # Should always have local client
        assert vb_manager.has_local()
