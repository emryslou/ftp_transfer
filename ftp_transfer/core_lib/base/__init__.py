from ftp_transfer.core_lib.base.channel import BaseChannel, BaseConfig

create_channel = BaseChannel.create
create_config = BaseConfig.create

__all__ = [
    "BaseChannel",
    "BaseConfig",
    "create_channel",
    "create_config"
]
