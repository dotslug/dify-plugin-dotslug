from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import DotslugAPIError, build_body, run_check


class CheckDomainsTool(Tool):
    """Check domain availability and registrar prices for one name (no handles)."""

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        try:
            name = str(tool_parameters.get("name") or "").strip()
            if not name:
                raise DotslugAPIError("Provide a name, e.g. launchgrid or launchgrid.store.")
            if len(name) > 128:
                raise DotslugAPIError("Name must be at most 128 characters.")
            body = {"name": name, **build_body(tool_parameters, include_handles=False)}
        except DotslugAPIError as exc:
            yield self.create_text_message(str(exc))
            return
        yield from run_check(self, body)
