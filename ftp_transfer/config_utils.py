import uuid
from typing import Dict, Any, Tuple, List, Optional
from datetime import datetime
from ftp_transfer.logger import logger
import os

def generate_trace_id() -> str:
    """生成一个唯一的追踪ID"""
    return str(uuid.uuid4())


def generate_archive_dir() -> str:
    """生成临时存档目录路径"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    archive_dir = os.path.join(os.path.expanduser('~'), '.local', 'share', 'ftp_transfer', 'archives', timestamp)
    return archive_dir
