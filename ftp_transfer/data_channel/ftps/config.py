from ftp_transfer.data_channel.ftp import FTPConfig
from typing import Dict, Any

class FTPSConfig(FTPConfig):
    type = "ftps"

    config_data: Dict[str, Any] = {}
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.config_data = {}
        self.config_config.append({
            "name": "是否隐式加密",
            "key": "tls_implicit",
            "type": "bool",
            "required": False,
            "default": False,
            "description": "FTPS加密模式",
        })
        # self.config_config = super().config_config.copy()
