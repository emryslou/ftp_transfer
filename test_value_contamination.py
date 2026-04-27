#!/usr/bin/env python3
"""演示Python中可变对象引用传递导致的值污染问题"""

class SimpleConfig:
    """简化版配置类，用于演示引用共享问题"""
    def __init__(self, value=None):
        # 直接使用传入的value引用，不做深拷贝
        self.value = value or {}

class SafeConfig:
    """安全版配置类，使用深拷贝避免引用共享"""
    def __init__(self, value=None):
        # 对字典类型的值进行深拷贝
        self.value = value.copy() if isinstance(value, dict) else (value or {})

def run_test_case_1():
    """测试场景1: 相同的外部字典传入不同实例"""
    print("\n=== 测试场景1: 相同的外部字典传入不同实例 ===")
    
    # 创建一个外部字典
    external_dict = {'a': 1, 'b': 2}
    print(f"外部字典初始值: {external_dict}")
    
    # 创建两个配置实例，传入同一个外部字典
    config1 = SimpleConfig(external_dict)
    config2 = SimpleConfig(external_dict)
    
    print(f"config1.value: {config1.value}")
    print(f"config2.value: {config2.value}")
    
    # 修改其中一个配置实例的值
    print("\n修改config1.value['a'] = 99")
    config1.value['a'] = 99
    
    # 查看所有值的变化
    print(f"config1.value: {config1.value}")
    print(f"config2.value: {config2.value}")  # 注意这里也被修改了
    print(f"外部字典当前值: {external_dict}")  # 外部字典也被修改了
    
    print("\n结论: 所有引用共享同一个字典对象，修改一个会影响所有")

def run_test_case_2():
    """测试场景2: 看起来不同的字典传入"""
    print("\n=== 测试场景2: 看起来不同的字典传入 ===")
    
    # 两个内容相同但实际是不同对象的字典
    dict1 = {'x': 10}
    dict2 = {'x': 10}  # 内容相同但内存地址不同的新字典
    
    print(f"dict1 内存地址: {id(dict1)}")
    print(f"dict2 内存地址: {id(dict2)}")
    
    config1 = SimpleConfig(dict1)
    config2 = SimpleConfig(dict2)
    
    print(f"config1.value 内存地址: {id(config1.value)}")
    print(f"config2.value 内存地址: {id(config2.value)}")
    
    # 修改config1的值
    print("\n修改config1.value['x'] = 99")
    config1.value['x'] = 99
    
    print(f"config1.value: {config1.value}")
    print(f"config2.value: {config2.value}")  # 这个没有被修改，因为是不同的字典
    
    print("\n结论: 当传入不同的字典对象时，SimpleConfig不会导致实例间的污染")

def run_test_case_3():
    """测试场景3: 类默认值导致的污染"""
    print("\n=== 测试场景3: 类默认值导致的污染 ===")
    
    # 定义一个有问题的类，使用可变对象作为默认参数
    class ProblematicConfig:
        def __init__(self, value={}):  # 危险: 使用可变对象作为默认参数
            self.value = value
    
    # 创建两个实例，都使用默认参数
    config1 = ProblematicConfig()
    config2 = ProblematicConfig()
    
    print(f"config1.value 内存地址: {id(config1.value)}")
    print(f"config2.value 内存地址: {id(config2.value)}")  # 注意: 两个实例共享同一个默认字典
    
    # 修改其中一个
    print("\n修改config1.value['a'] = 5")
    config1.value['a'] = 5
    
    print(f"config1.value: {config1.value}")
    print(f"config2.value: {config2.value}")  # 这个也被修改了！
    
    print("\n结论: Python中可变对象作为默认参数时，会在所有实例间共享")

def run_test_case_4():
    """测试场景4: SafeConfig解决引用共享问题"""
    print("\n=== 测试场景4: SafeConfig解决引用共享问题 ===")
    
    # 创建一个外部字典
    external_dict = {'key': 'original'}
    print(f"外部字典初始值: {external_dict}")
    
    # 使用SafeConfig创建两个实例
    safe1 = SafeConfig(external_dict)
    safe2 = SafeConfig(external_dict)
    
    print(f"safe1.value: {safe1.value}")
    print(f"safe2.value: {safe2.value}")
    
    # 修改其中一个实例的值
    print("\n修改safe1.value['key'] = 'modified'")
    safe1.value['key'] = 'modified'
    
    # 查看所有值
    print(f"safe1.value: {safe1.value}")
    print(f"safe2.value: {safe2.value}")  # 没有被修改，因为深拷贝了
    print(f"外部字典当前值: {external_dict}")  # 外部字典也没有被修改
    
    print("\n结论: 深拷贝确保每个实例拥有独立的数据副本")

def main():
    print("Python字典按引用传递演示")
    print("=" * 50)
    print("关键点: Python中的字典是可变对象，赋值操作传递的是引用而不是副本")
    print("=" * 50)
    
    run_test_case_1()
    run_test_case_2()
    run_test_case_3()
    run_test_case_4()
    
    print("\n" + "=" * 50)
    print("总结:")
    print("1. 当多个配置实例引用同一个字典对象时，修改一个会影响所有")
    print("2. 即使传入内容相同的不同字典对象，只要不共享引用就不会相互影响")
    print("3. 类默认参数中的可变对象会在所有实例间共享，这是Python的一个常见陷阱")
    print("4. 通过深拷贝可以确保每个配置实例拥有独立的数据副本，避免值污染")

if __name__ == "__main__":
    main()