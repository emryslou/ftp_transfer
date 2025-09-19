#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
SFTP连接测试脚本
用于验证ftp_operations.py中的connect_sftp函数是否能成功连接到指定的SFTP服务器
"""

import os
import sys
import traceback

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ftp_transfer.ftp_operations import connect_sftp, close_sftp
from ftp_transfer.logger import setup_logger

# 设置日志
logger = setup_logger("sftp_test")
if logger is None:
    # 如果logger为None，创建一个简单的日志记录器
    import logging
    logger = logging.getLogger("sftp_test")
    logger.setLevel(logging.INFO)
    handler = logging.StreamHandler()
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)


def test_sftp_connection():
    """测试SFTP连接"""
    try:
        # 用户提供的连接信息
        host = "192.168.1.25"
        port = 22
        user = "share"
        password = "aaaaaa"
        ignore_known_hosts = False  # 忽略known_hosts检查，避免连接失败
        key_file = None  # 可以在此处指定私钥文件路径，如 "/path/to/id_rsa"
        passphrase = None  # 如果私钥有密码保护，可以在此处提供
        
        print(f"\n尝试连接到SFTP服务器: {host}:{port} (用户名: {user})")
        if key_file:
            print(f"使用私钥文件: {key_file}")
        else:
            print("使用密码认证")
        
        # 尝试连接
        sftp_client = connect_sftp(
            host=host,
            user=user,
            password=password,
            port=port,
            key_file=key_file,
            passphrase=passphrase,
            ignore_known_hosts=ignore_known_hosts
        )
        
        print("连接成功！尝试列出当前目录的文件...")
        
        # 尝试列出当前目录的文件
        try:
            files = sftp_client.listdir('.')
            print(f"成功获取目录内容，共 {len(files)} 个文件/文件夹:")
            if files:
                for file in files:
                    print(f"  - {file}")
            else:
                print("  目录为空")
        except Exception as e:
            print(f"列出目录内容时出错: {str(e)}")
            logger.error(traceback.format_exc())
        
        # 关闭连接
        close_sftp(sftp_client)
        print("SFTP连接已关闭")
        
        return True
    except Exception as e:
        print(f"连接失败: {str(e)}")
        logger.error(traceback.format_exc())
        # 打印详细的错误信息，帮助调试
        print("\n详细错误信息:")
        traceback.print_exc()
        
        # 提供解决方案建议
        print("\n解决方案建议:")
        print("1. 根据错误信息，服务器可能只支持公钥认证('publickey')，不支持密码认证")
        print("2. 请获取有效的私钥文件，并在test_sftp_connection.py脚本中设置key_file参数")
        print("3. 如果私钥有密码保护，请同时设置passphrase参数")
        print("4. 示例：key_file = '/path/to/your/private_key'")
        print("   passphrase = 'your_passphrase'  # 如果私钥有密码保护")
        
        return False


if __name__ == "__main__":
    print("SFTP连接测试工具")
    print("=" * 50)
    
    success = test_sftp_connection()
    
    print("=" * 50)
    if success:
        print("测试成功: SFTP连接功能正常")
        sys.exit(0)
    else:
        print("测试失败: SFTP连接功能存在问题")
        sys.exit(1)