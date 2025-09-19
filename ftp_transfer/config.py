import yaml
import getpass
import traceback
import os
from loguru import logger
from typing import Dict, Any, Optional

def load_config(config_path: str) -> Dict[str, Any]:
    """
    加载YAML配置文件
    
    :param config_path: 配置文件路径
    :return: 配置字典
    """
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
            logger.info(f"成功加载配置文件: {config_path}")
            return config
    except FileNotFoundError:
        logger.error(f"配置文件不存在: {config_path}")
        logger.debug(traceback.format_exc())
        raise
    except yaml.YAMLError as e:
        logger.error(f"配置文件格式错误: {str(e)}")
        logger.debug(traceback.format_exc())
        raise
    except Exception as e:
        logger.error(f"加载配置文件失败: {str(e)}")
        logger.debug(traceback.format_exc())
        raise