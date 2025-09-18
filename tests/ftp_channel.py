import unittest
from ftp_transfer.core_lib.base import create_channel, create_config
from ftp_transfer.data_channel.ftp.channel import FTPChannel

class TestFTPChannel(unittest.TestCase):
    def test_init(self):
        pass
    def test_get_data(self):
        config = create_config("ftp", "source", {
            "host": "192.168.1.13",
            "port": 2123,
            "username": "NasSrv",
            "password": "1",
            "timeout": 10,
            "passive": True,
            "encoding": "gbk",
        })
        channel = create_channel("ftp", "source", config=config)
        assert isinstance(channel, FTPChannel)
        assert channel.name == "source"
        data = channel.get_data("/demo")
        print(data)
        self.assertIsNotNone(data)

if __name__ == "__main__":
    unittest.main()
