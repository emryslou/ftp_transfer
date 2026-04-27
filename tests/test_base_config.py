import unittest
from ftp_transfer.core.base.config import BaseConfig

class TestConfig(BaseConfig):
    type = 'test'
    __data: dict[str, str] = {}
    __default_data = {
        'default_key': 'default_value',
    }

class TestFixedBaseConfig(unittest.TestCase):
    
    def test_init_and_getattr(self):
        # 测试初始化和属性访问
        config = TestConfig({'custom_key': 'custom_value'})
        self.assertEqual(config.custom_key, 'custom_value')
        self.assertEqual(config.default_key, 'default_value')
        self.assertIsNone(config.non_existent_key)
    
    def test_setattr(self):
        # 测试属性设置
        config = TestConfig()
        config.new_key = 'new_value'
        self.assertEqual(config.new_key, 'new_value')
    
    def test_config_method(self):
        # 测试config方法
        config = TestConfig({'key1': 'value1', 'key2': 'value2'})
        config_dict = config.config()
        self.assertEqual(config_dict['key1'], 'value1')
        self.assertEqual(config_dict['key2'], 'value2')

if __name__ == '__main__':
    unittest.main()