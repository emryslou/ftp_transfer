from ftp_transfer.core_lib.base import BaseConfig
from typing import Dict, Any, List

class FTPConfig(BaseConfig):
    type = "ftp"

    config_config: List[Dict[str, Any]] = [
        {
            "key": "host",
            "name": "主机IP",
            "type": "str",
            "required": True,
            "description": "FTP主机IP",
        },
        {
            "key": "port",
            "name": "端口",
            "type": "int",
            "required": True,
            "default": 21,
            "description": "FTP端口",
        },
        {
            "key": "username",
            "name": "用户名",
            "type": "str",
            "required": True,
            "default": "anonymous",
            "description": "FTP用户名",
        },
        {
            "key": "password",
            "name": "密码",
            "type": "str",
            "required": True,
            "input_type": "password",
            "default": "anonymous@",
            "showBy": {
                "key": "username",
                "validator": "neq",
                "value": "anonymous",
            },
            "description": "FTP密码",
        },
        {
            "key": "encoding",
            "name": "编码",
            "type": "str",
            "required": False,
            "default": "utf-8",
            "description": "FTP编码",
        },
        {
            "key": "timeout",
            "name": "超时时间",
            "type": "float",
            "required": False,
            "default": 15.0,
            "description": "FTP超时时间",
        },
        {
            "key": "pasv",
            "name": "被动模式",
            "type": "bool",
            "required": False,
            "default": True,
            "description": "FTP被动模式",
        },
    ]
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.config_data = {}
