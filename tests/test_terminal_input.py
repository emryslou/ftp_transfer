#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试需要终端输入的方法的示例代码

这个文件演示了如何使用unittest.mock.patch来模拟终端输入，
从而实现对需要用户交互的函数进行自动化测试。
"""

import unittest
from unittest.mock import patch, MagicMock
from ftp_transfer.data_channel.base.config import BaseConfig
from getpass import getpass


def demonstrate_simple_input_mocking():
    """
    演示如何模拟基本的input函数
    """
    print("\n=== 演示1: 模拟基本的input函数 ===")
    
    # 模拟用户输入的响应
    test_inputs = ["testuser", "password123"]
    
    # 使用patch模拟builtins.input函数
    with patch('builtins.input', side_effect=test_inputs) as mock_input:
        # 这里可以调用需要input的函数
        username = input("请输入用户名: ")  # 会返回testuser
        password = input("请输入密码: ")   # 会返回password123
        
        # 验证结果是否符合预期
        print(f"用户名: {username}")
        print(f"密码: {password}")
        print(f"input函数被调用了 {mock_input.call_count} 次")
        print(f"第一次调用的参数: {mock_input.call_args_list[0]}")
        print(f"第二次调用的参数: {mock_input.call_args_list[1]}")


def demonstrate_getpass_mocking():
    """
    演示如何模拟getpass函数
    """
    print("\n=== 演示2: 模拟getpass函数 ===")
    
    # 模拟密码输入
    test_password = "secret123"
    
    # 使用patch模拟getpass.getpass函数
    with patch('getpass.getpass', return_value=test_password) as mock_getpass:
        # 这里可以调用需要getpass的函数
        password = getpass("请输入密码: ")  # 会返回secret123
        
        # 验证结果是否符合预期
        print(f"密码: {password}")
        print(f"getpass函数被调用了 {mock_getpass.call_count} 次")
        print(f"调用的参数: {mock_getpass.call_args}")


def demonstrate_combined_mocking():
    """
    演示如何同时模拟input和getpass函数
    """
    print("\n=== 演示3: 同时模拟input和getpass函数 ===")
    
    # 模拟普通输入
    test_inputs = ["testuser", "localhost", "22"]
    # 模拟密码输入
    test_passwords = ["secret123"]
    
    # 同时patch input和getpass
    with patch('builtins.input', side_effect=test_inputs) as mock_input, \
         patch('getpass.getpass', side_effect=test_passwords) as mock_getpass:
        # 这里可以调用同时需要input和getpass的函数
        username = input("用户名: ")
        host = input("主机: ")
        port = input("端口: ")
        password = getpass("密码: ")
        
        # 验证结果是否符合预期
        print(f"用户名: {username}")
        print(f"主机: {host}")
        print(f"端口: {port}")
        print(f"密码: {password}")
        print(f"input函数被调用了 {mock_input.call_count} 次")
        print(f"getpass函数被调用了 {mock_getpass.call_count} 次")


def demonstrate_input_validation():
    """
    演示如何测试包含输入验证逻辑的函数
    """
    print("\n=== 演示4: 测试输入验证逻辑 ===")
    
    # 模拟用户输入，包括无效输入和有效输入
    test_inputs = ["abc", "123"]  # 先输入无效的字符串，再输入有效的整数
    
    # 定义一个需要整数输入的函数
    def get_integer_input(prompt):
        while True:
            try:
                value = int(input(prompt))
                return value
            except ValueError:
                print("输入无效，请输入一个整数")
    
    with patch('builtins.input', side_effect=test_inputs):
        # 调用函数并验证结果
        result = get_integer_input("请输入一个整数: ")
        print(f"最终输入的整数: {result}")


class ExampleConfig(BaseConfig):
    """用于测试的配置类"""
    type = "example"
    name = "example"
    
    config_config = [
        {
            "key": "host",
            "type": "str",
            "required": True,
            "name": "主机",
            "description": "服务器主机名",
        },
        {
            "key": "port",
            "type": "int",
            "required": True,
            "name": "端口",
            "description": "服务器端口号",
        },
        {
            "key": "username",
            "type": "str",
            "required": True,
            "name": "用户名",
            "description": "用户名",
        },
        {
            "key": "password",
            "type": "str",
            "required": True,
            "name": "密码",
            "description": "密码",
            "input_type": "password",
        },
    ]


def demonstrate_config_mocking():
    """
    演示如何测试BaseConfig的get_from_cls方法
    """
    print("\n=== 演示5: 测试BaseConfig的get_from_cls方法 ===")
    
    # 创建配置实例
    config = ExampleConfig()
    
    # 模拟普通输入
    test_inputs = ["localhost", "22", "admin"]
    # 模拟密码输入（需要输入两次且相同）
    test_passwords = ["secret123", "secret123"]
    
    # 同时patch input和getpass
    with patch('builtins.input', side_effect=test_inputs) as mock_input, \
         patch('getpass.getpass', side_effect=test_passwords) as mock_getpass:
        # 调用需要终端输入的方法
        result = config.get_from_cls()
        
        # 显示结果
        print(f"配置结果: {result}")
        print(f"input函数被调用了 {mock_input.call_count} 次")
        print(f"getpass函数被调用了 {mock_getpass.call_count} 次")
        
        # 验证结果是否符合预期
        assert result["host"] == "localhost", "主机名不匹配"
        assert result["port"] == 22, "端口号不匹配"
        assert result["username"] == "admin", "用户名不匹配"
        assert result["password"] == "secret123", "密码不匹配"
        print("所有验证都通过了！")


def demonstrate_existing_data_mocking():
    """
    演示当已有配置数据时，不会调用终端输入
    """
    print("\n=== 演示6: 测试当已有配置数据时的情况 ===")
    
    # 创建配置实例并设置现有数据
    config = ExampleConfig()
    existing_data = {
        "host": "localhost",
        "port": 22,
        "username": "admin",
        "password": "secret"
    }
    config.config_data = existing_data
    
    # 创建mock对象来验证是否被调用
    mock_input = MagicMock()
    mock_getpass = MagicMock()
    
    # 同时patch input和getpass
    with patch('builtins.input', mock_input), \
         patch('getpass.getpass', mock_getpass):
        # 调用方法
        result = config.get_from_cls()
        
        # 显示结果
        print(f"配置结果: {result}")
        print(f"input函数是否被调用: {mock_input.called}")
        print(f"getpass函数是否被调用: {mock_getpass.called}")
        
        # 验证结果是否直接返回现有数据
        assert result == existing_data, "配置数据不匹配"
        print("验证通过，直接返回了现有数据！")


def demonstrate_password_mismatch():
    """
    演示密码输入不匹配的情况
    """
    print("\n=== 演示7: 测试密码输入不匹配的情况 ===")
    
    # 创建配置实例
    config = ExampleConfig()
    
    # 模拟普通输入
    test_inputs = ["localhost", "22", "admin"]
    # 模拟密码输入（先输入不匹配的密码，再输入匹配的密码）
    test_passwords = ["password1", "password2", "secret123", "secret123"]
    
    # 同时patch input和getpass
    with patch('builtins.input', side_effect=test_inputs) as mock_input, \
         patch('getpass.getpass', side_effect=test_passwords) as mock_getpass:
        # 调用需要终端输入的方法
        result = config.get_from_cls()
        
        # 显示结果
        print(f"配置结果: {result}")
        print(f"input函数被调用了 {mock_input.call_count} 次")
        print(f"getpass函数被调用了 {mock_getpass.call_count} 次")
        
        # 验证最终结果是否符合预期
        assert result["host"] == "localhost", "主机名不匹配"
        assert result["port"] == 22, "端口号不匹配"
        assert result["username"] == "admin", "用户名不匹配"
        assert result["password"] == "secret123", "密码不匹配"
        print("所有验证都通过了！")


def main():
    """主函数，运行所有演示"""
    print("===== 自动测试需要终端输入的方法示例 =====")
    
    # 运行所有演示
    demonstrate_simple_input_mocking()
    demonstrate_getpass_mocking()
    demonstrate_combined_mocking()
    demonstrate_input_validation()
    demonstrate_config_mocking()
    demonstrate_existing_data_mocking()
    demonstrate_password_mismatch()
    
    print("\n===== 所有演示完成 =====")
    print("\n总结:")
    print("1. 使用unittest.mock.patch可以模拟input和getpass函数")
    print("2. side_effect参数可以提供一个值列表，每次调用返回不同的值")
    print("3. 可以通过mock对象的属性（如call_count, called等）来验证函数调用情况")
    print("4. 对于需要验证用户输入的场景，可以模拟多次输入直到得到正确的值")
    print("5. 这种方法可以让你自动化测试需要用户交互的函数，无需手动输入")


if __name__ == "__main__":
    main()