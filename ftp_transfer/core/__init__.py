from .base.config import BaseConfig


def create_config(type:str, *args, **kwargs) -> BaseConfig:
    for plugin in BaseConfig.plugins():
        if plugin.type == type: 
            return plugin(*args, **kwargs)
    
    raise ValueError(f'Config type {type} not found')


__all__ = [
    'create_config', 'BaseConfig'
]
