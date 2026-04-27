import unittest
from ftp_transfer.core import BaseConfig, create_config
from typing import Union

class TestConfig(BaseConfig):
    type = 'test'

    _data: dict[str, any]
    _default_data: dict[str, any]
    _validators: list[Union[callable, dict]]
    

class TestBaseConfigInit(unittest.TestCase):

    def test_init_with_nothing(self):
        config = create_config('test')
        self.assertIsInstance(config, TestConfig)
        self.assertEqual(config.type, 'test')
        self.assertEqual(config.config(), {}, '初始化之后配置应该为空')
        self.assertIn(config.__class__, BaseConfig.plugins())
    
    def test_init_with_data(self):
        config = create_config('test', data={'a': 1, 'b': 2})
        self.assertEqual(config.config(), {'a': 1, 'b': 2})
        self.assertEqual(config.a, 1)
        self.assertEqual(config.b, 2)
        with self.assertRaises(AttributeError):
            config.c

    def test_init_with_default_data(self):
        class Test1Config(BaseConfig):
            type = 'test1'

        config1 = create_config('test1', default_data={'a': 1, 'b': 2})
        self.assertIsInstance(config1, Test1Config)
        self.assertIn(config1.__class__, BaseConfig.plugins())
        self.assertEqual(config1.config(), {'a': 1, 'b': 2})
        self.assertEqual(config1.a, 1)
        self.assertEqual(config1.b, 2)
        with self.assertRaises(AttributeError):
            config1.c
        
        config1.a = 3
        self.assertEqual(config1.a, 3)
        self.assertEqual(config1.config(), {'a': 3, 'b': 2})
    
    def test_init_with_validators(self):
        class Test2Config(BaseConfig):
            type = 'test2'

            _data = {}
            _default_data = {}
            _validators = []
        
        config2 = create_config('test2', validators=[{
            'name': 'a',
            'description': 'a field, but useless',
            'default': '3',
            'type': int,
            'required': True,
        }])

        self.assertIn(config2.__class__, BaseConfig.plugins())
        self.assertEqual(config2.config(), {'a': '3'})
        self.assertEqual(config2.a, '3')
        
        config2.a = 'a'
        self.assertEqual(config2.config(), {'a': 'a'})
        with self.assertRaises(AttributeError):
            config2.c
        
        config2.c = 11
        self.assertEqual(config2.config(), {'a': 'a', 'c': 11})
        self.assertEqual(config2.c, 11)
    
    def test_init_define_data(self):
        class Test3Config(BaseConfig):
            type = 'test3'
            _data = {
                'a': '355332',
            }
            _default_data = {}
            _validators = []
        
        config3 = create_config('test3')
        self.assertIsInstance(config3, Test3Config)
        self.assertEqual(config3.config(), {'a': '355332'})
        self.assertEqual(config3.a, '355332')
        
     
if __name__ == '__main__':
    unittest.main()
