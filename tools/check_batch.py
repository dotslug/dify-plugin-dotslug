from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import DotslugAPIError, build_body, parse_names, run_check


class CheckBatchTool(Tool):
    """Check domains and handles for a batch of candidate names."""

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        try:
            body = {"names": parse_names(tool_parameters.get("names")), **build_body(tool_parameters)}
        except DotslugAPIError as exc:
            yield self.create_text_message(str(exc))
            return
        yield from run_check(self, body)
