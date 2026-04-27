#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""模拟Config类中的引用共享问题"""

class BaseConfig:
    """简化版的BaseConfig类"""
    __plugins__ = []
    __special_attrs__ = [
        {'attr': 'data', 'type': dict, 'default': {}},
        {'attr': 'default_data', 'type': dict, 'default': {}}
    ]
    
    def __init_subclass__(cls):
        cls.__plugins__.append(cls)
        
    def __init__(self, **kwargs):
        # 初始化数据和默认数据 - 不进行深拷贝的版本
        for attr_cfg in self.__special_attrs__:
            attr_name = attr_cfg['attr']
            value = kwargs.get(attr_name, None)
            # 不进行深拷贝
            setattr(self, f"_{attr_name}", value or attr_cfg.get('default', None))
    
    def config(self):
        # 返回合并后的配置
        result = {}
        if hasattr(self, '_default_data'):
            result.update(self._default_data)
        if hasattr(self, '_data'):
            result.update(self._data)
        return result
    
    def __setattr__(self, name, value):
        # 简化版的__setattr__
        if name.startswith('_'):
            # 对于私有属性，直接设置
            object.__setattr__(self, name, value)
        else:
            # 对于普通属性，设置到_data中
            if not hasattr(self, '_data'):
                object.__setattr__(self, '_data', {})
            self._data[name] = value
    
    def __getattr__(self, name):
        # 简化版的__getattr__
        if hasattr(self, '_data') and name in self._data:
            return self._data[name]
        if hasattr(self, '_default_data') and name in self._default_data:
            return self._default_data[name]
        raise AttributeError(f'No attribute {name}')

class SafeBaseConfig:
    """修复后的BaseConfig类，包含深拷贝逻辑"""
    __plugins__ = []
    __special_attrs__ = [
        {'attr': 'data', 'type': dict, 'default': {}},
        {'attr': 'default_data', 'type': dict, 'default': {}}
    ]
    
    def __init_subclass__(cls):
        cls.__plugins__.append(cls)
        
    def __init__(self, **kwargs):
        # 初始化数据和默认数据 - 包含深拷贝的版本
        for attr_cfg in self.__special_attrs__:
            attr_name = attr_cfg['attr']
            value = kwargs.get(attr_name, None)
            # 对于字典类型，创建深拷贝以避免共享引用
            default_value = attr_cfg.get('default', None)
            if isinstance(default_value, dict):
                default_value = default_value.copy()
            if isinstance(value, dict):
                value = value.copy()
            setattr(self, f"_{attr_name}", value or default_value)
    
    def config(self):
        # 返回合并后的配置
        result = {}
        if hasattr(self, '_default_data'):
            result.update(self._default_data)
        if hasattr(self, '_data'):
            result.update(self._data)
        return result
    
    def __setattr__(self, name, value):
        # 简化版的__setattr__
        if name.startswith('_'):
            # 对于私有属性，直接设置
            object.__setattr__(self, name, value)
        else:
            # 对于普通属性，设置到_data中
            if not hasattr(self, '_data'):
                object.__setattr__(self, '_data', {})
            self._data[name] = value
    
    def __getattr__(self, name):
        # 简化版的__getattr__
        if hasattr(self, '_data') and name in self._data:
            return self._data[name]
        if hasattr(self, '_default_data') and name in self._default_data:
            return self._default_data[name]
        raise AttributeError(f'No attribute {name}')

# 模拟test_config.py中的测试类
class TestConfig(BaseConfig):
    type = 'test'

class SafeTestConfig(SafeBaseConfig):
    type = 'safe_test'

# 模拟create_config函数
def create_config(type_name, **kwargs):
    for plugin in BaseConfig.__plugins__:
        if hasattr(plugin, 'type') and plugin.type == type_name:
            return plugin(**kwargs)
    raise ValueError(f'Config type {type_name} not found')

def safe_create_config(type_name, **kwargs):
    for plugin in SafeBaseConfig.__plugins__:
        if hasattr(plugin, 'type') and plugin.type == type_name:
            return plugin(**kwargs)
    raise ValueError(f'Config type {type_name} not found')

def simulate_test_config_issue():
    print("=" * 50)
    print("模拟test_config.py中的引用共享问题")
    print("=" * 50)
    
    # 测试场景1: 使用有问题的BaseConfig
    print("\n测试1: 使用有问题的BaseConfig")
    
    # 模拟test_init_with_default_data测试
    print("执行第一个测试 (模拟test_init_with_default_data):")
    test_default_data = {'a': 1, 'b': 2}
    config1 = create_config('test', default_data=test_default_data)
    print(f"  config1.config() = {config1.config()}")
    
    # 修改config1中的值
    config1.a = 3
    print(f"  修改config1.a = 3后，config1.config() = {config1.config()}")
    
    # 模拟test_init_with_nothing测试
    print("执行第二个测试 (模拟test_init_with_nothing):")
    config2 = create_config('test')
    print(f"  config2.config() = {config2.config()}")
    # 问题: config2不应该包含'a'，但实际上包含了，因为引用共享
    
    # 测试场景2: 使用修复后的SafeBaseConfig
    print("\n测试2: 使用修复后的SafeBaseConfig")
    
    # 模拟test_init_with_default_data测试
    print("执行第一个测试 (模拟test_init_with_default_data):")
    test_default_data2 = {'a': 1, 'b': 2}
    safe_config1 = safe_create_config('safe_test', default_data=test_default_data2)
    print(f"  safe_config1.config() = {safe_config1.config()}")
    
    # 修改safe_config1中的值
    safe_config1.a = 3
    print(f"  修改safe_config1.a = 3后，safe_config1.config() = {safe_config1.config()}")
    
    # 模拟test_init_with_nothing测试
    print("执行第二个测试 (模拟test_init_with_nothing):")
    safe_config2 = safe_create_config('safe_test')
    print(f"  safe_config2.config() = {safe_config2.config()}")
    # 修复后: safe_config2不包含'a'，因为使用了深拷贝
    
    print("\n" + "=" * 50)
    print("关键点解释:")
    print("1. 即使是外部传入的value，Python中字典也是按引用传递的")
    print("2. 在第一个测试中，修改config1后，由于引用共享，影响了后续创建的config2")
    print("3. 在第二个测试中，由于使用了深拷贝，每个实例都有自己独立的数据，不会相互影响")
    print("=" * 50)
    
if __name__ == "__main__":
    simulate_test_config_issue()