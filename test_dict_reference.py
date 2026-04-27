#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""测试Python中字典引用共享问题"""

class ConfigWithoutCopy:
    """不进行深拷贝的配置类"""
    def __init__(self, data=None):
        # 直接使用传入的字典引用
        self.data = data or {}

class ConfigWithCopy:
    """进行深拷贝的配置类"""
    def __init__(self, data=None):
        # 创建深拷贝以避免引用共享
        if isinstance(data, dict):
            self.data = data.copy()
        else:
            self.data = data or {}

def test_dict_reference_sharing():
    print("=" * 50)
    print("测试字典引用共享问题")
    print("=" * 50)
    
    # 测试场景1: 使用不进行深拷贝的配置类
    print("\n测试1: 使用不进行深拷贝的配置类")
    
    # 创建一个共享的字典
    shared_dict = {'a': 1, 'b': 2}
    print(f"原始共享字典: {shared_dict}")
    
    # 创建两个配置实例，使用同一个共享字典
    config1 = ConfigWithoutCopy(shared_dict)
    config2 = ConfigWithoutCopy(shared_dict)
    
    # 修改第一个配置实例的数据
    config1.data['a'] = 999
    
    # 查看结果
    print(f"修改config1后，config1.data: {config1.data}")
    print(f"修改config1后，config2.data: {config2.data}")  # 注意这里也被修改了
    print(f"修改config1后，shared_dict: {shared_dict}")  # 原始字典也被修改了
    
    # 测试场景2: 使用进行深拷贝的配置类
    print("\n测试2: 使用进行深拷贝的配置类")
    
    # 创建一个新的共享字典
    shared_dict2 = {'x': 10, 'y': 20}
    print(f"原始共享字典: {shared_dict2}")
    
    # 创建两个配置实例，使用同一个共享字典，但进行深拷贝
    config3 = ConfigWithCopy(shared_dict2)
    config4 = ConfigWithCopy(shared_dict2)
    
    # 修改第三个配置实例的数据
    config3.data['x'] = 999
    
    # 查看结果
    print(f"修改config3后，config3.data: {config3.data}")
    print(f"修改config3后，config4.data: {config4.data}")  # 这里保持不变
    print(f"修改config3后，shared_dict2: {shared_dict2}")  # 原始字典也保持不变
    
    # 测试场景3: 在unittest中的情况
    print("\n测试3: 模拟unittest中的情况")
    
    # 模拟测试函数1
    def test_func1():
        # 创建一个字典并修改它
        test_data = {'param': 'value'}
        config = ConfigWithoutCopy(test_data)
        config.data['modified'] = True
        return config
    
    # 模拟测试函数2
    def test_func2():
        # 不传入任何数据
        config = ConfigWithoutCopy()
        # 假设内部某处有共享的默认字典引用
        # 这里模拟了一个潜在的问题场景
        return config
    
    # 模拟类级别的默认字典
    default_dict = {}
    ConfigWithoutCopy.default_data = default_dict
    
    # 运行测试函数1
    config_a = test_func1()
    print(f"测试函数1后的config_a.data: {config_a.data}")
    print(f"测试函数1后的default_dict: {default_dict}")
    
    # 运行测试函数2
    config_b = test_func2()
    print(f"测试函数2后的config_b.data: {config_b.data}")
    
    print("\n" + "=" * 50)
    print("结论: 即使是外部传入的字典，也需要进行深拷贝来避免引用共享问题")
    print("=" * 50)
    
if __name__ == "__main__":
    test_dict_reference_sharing()