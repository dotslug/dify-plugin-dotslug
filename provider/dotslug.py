from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from tools.utils import DotslugAPIError, validate_api_key


class DotslugProvider(ToolProvider):
    """Credential validator for the Dotslug Dify tool plugin."""

    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        api_key = str(credentials.get("dotslug_api_key") or "").strip()
        if not api_key:
            # Anonymous Core checks need no key; nothing to validate and no units spent.
            return
        try:
            validate_api_key(api_key)
        except DotslugAPIError as exc:
            raise ToolProviderCredentialValidationError(str(exc)) from exc
