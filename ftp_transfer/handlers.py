from ftp_transfer.core_lib.base import create_config
import ftp_transfer.data_channel as _

def test_config():
    config_items = [
        {
            'type' : 'ftp',
            'name' : 'source',
            'title': '源数据',
        },
        {
            'type' : 'ftps',
            'name' : 'destination',
            'title': '目标数据',
        },
    ]

    total_config = {}

    for config in config_items:
        total_config[config['name']] = create_config(**config).get_from_cls(config['title'])
    print(total_config)
