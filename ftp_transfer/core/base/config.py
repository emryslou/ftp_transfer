
from typing import Type, Union

__ATTR_DATA__           = 'data'
__ATTR_DEFAULT_DATA__   = 'default_data'
__ATTR_VALIDATORS__     = 'validators'

class BaseConfig(object):
    __plugins__: list[type['BaseConfig']] = []

    _data: dict[str, any]
    _default_data: dict[str, any]
    _validators: list[Union[callable, dict]]

    type: str
    
    def __init_subclass__(cls, *args, **kwargs) -> None:
        super().__init_subclass__(*args, **kwargs)
        cls.__plugins__.append(cls)
    
    def __init__(self, *args, **kwargs) -> None:
        # 先初始化属性为空字典/列表，确保实例有自己的副本
        # self._data = {}
        # self._default_data = {}
        # self._validators = []
        
        # 获取传入的配置数据，并进行深拷贝
        data = kwargs.get(__ATTR_DATA__, {})
        default_data = kwargs.get(__ATTR_DEFAULT_DATA__, {})
        validators = kwargs.get(__ATTR_VALIDATORS__, [])
        
        # 对字典类型的数据进行深拷贝
        if isinstance(data, dict):
            self._data.update(data)
        if isinstance(default_data, dict):
            self._default_data.update(default_data)
        
        # 添加验证器
        if isinstance(validators, list):
            self._validators.extend(validators)
        
        if self._validators:
            self._validate_config() 

    @classmethod
    def plugins(cls) -> list[type['BaseConfig']]:
        return cls.__plugins__
    
    def __getattr__(self, name: str) -> any:
        if name in self._data:
            return self._data[name]
        
        raise AttributeError(f'Config object has no attribute {name}')
    
    def __setattr__(self, name: str, value: any) -> None:
        self._data[name] = value
    
    def _validate_config(self) -> None:
        if hasattr(self, '_%s' % __ATTR_VALIDATORS__):
            validators = getattr(self, '_%s' % __ATTR_VALIDATORS__)
            default_data = {
               validator['name'] : validator['default'] 
               for validator in validators  
               if 'default' in validator
            }
            # 确保_default_data存在
            if not hasattr(self, '_%s' % __ATTR_DEFAULT_DATA__):
                setattr(self, '_%s' % __ATTR_DEFAULT_DATA__, {})
            self._default_data.update(default_data)

    
    def config(self) -> dict[str, any]:
        # 返回合并后的配置
        result = {}
        result.update(self._default_data)
        result.update(self._data)

        return result
    
    def set_config(self, data: dict[str, any]) -> None:
        setattr(self, '_%s' % __ATTR_DATA__, data)

    def set_default_config(self, data: dict[str, any]) -> None:
        setattr(self, '_%s' % __ATTR_DEFAULT_DATA__, data)        
    
    def reset_config(self) -> None:
        self.set_config({})     
            
    def reset_default_config(self) -> None:
        self.set_default_config({})
