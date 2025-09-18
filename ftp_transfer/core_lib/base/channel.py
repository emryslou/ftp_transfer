from abc import abstractmethod
from typing import Dict, AnyStr, List, Any
from ftp_transfer.core_lib.base.config import BaseConfig

class BaseChannel:
    type: str
    name: str

    plugins: List["BaseChannel"] = []

    __instances: Dict[AnyStr, Dict[AnyStr, "BaseChannel"]] = {}

    config: Dict[str, Any]

    def __init__(self, name: str, config: "BaseConfig", *args, **kwargs):
        self.name = name
        self.config = config.get_config_data()
        self.channel_init()

    def __init_subclass__(cls, *args, **kwargs) -> None:
        super().__init_subclass__(*args, **kwargs)
        cls.plugins.append(cls)
    
    @classmethod
    def create(cls, type: str, name: str, *args, **kwargs) -> "BaseChannel":
        if type in cls.__instances and name in cls.__instances[type]:
            return cls.__instances[type][name]
        
        if type not in cls.__instances:
            cls.__instances[type] = {}
        
        for plugin in cls.plugins:
            if plugin.type == type:
                instance = plugin(name, *args, **kwargs)
                cls.__instances[type][name] = instance
                return instance
        raise ValueError(f"Plugin {name} not found")
    
    def get(self, key: str, default: Any = None) -> Any:
        return self.config.get(key, default)
    
    @classmethod
    def create_from_config(cls, type: str, config: "BaseConfig") -> "BaseChannel":
        return cls.create(type, config.name, config=config)

    def channel_init(self):
        pass

    @abstractmethod
    def get_data(self, *args, **kwargs) -> Any:
        pass

    @abstractmethod
    def put_data(self, *args, **kwargs) -> Any:
        pass
    
    @abstractmethod
    def close(self, *args, **kwargs) -> Any:
        pass

    @abstractmethod
    def __enter__(self, *args, **kwargs) -> Any:
        self.channel_init()

    @abstractmethod
    def __exit__(self, *args, **kwargs) -> Any:
        self.close()

    @abstractmethod
    def __str__(self) -> str:
        pass

    @abstractmethod
    def __repr__(self) -> str:
        pass
