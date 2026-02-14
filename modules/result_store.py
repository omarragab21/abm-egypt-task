import json
import aiofiles
import os
from typing import Dict, Any
from modules.logger import StructuredLogger

logger = StructuredLogger(__name__)

class ResultStore:
    def __init__(self, filepath: str):
        self.filepath = filepath
        self._ensure_dir()

    def _ensure_dir(self):
        dirname = os.path.dirname(self.filepath)
        if dirname and not os.path.exists(dirname):
            os.makedirs(dirname)

    async def save(self, data: Dict[str, Any]):
        """Appends a result record to the JSONL file."""
        try:
            async with aiofiles.open(self.filepath, mode='a') as f:
                await f.write(json.dumps(data) + '\n')
        except Exception as e:
            logger.error("Failed to save result", error=str(e))
