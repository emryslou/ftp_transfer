from ftp_transfer.data_channel.ftp import FTPChannel
import ftplib
from loguru import logger

logger = logger.bind(name=__package__)

class FTPSChannel(FTPChannel):
    type = "ftps"


    def channel_init(self) -> None:
        ftp = ftplib.FTP_TLS(
                host=self.config.get("host"),
                port=self.config.get("port"),
                encoding=self.config.get("encoding"),
                timeout=self.config.get("timeout"),
            )
        ftp.login(
                user=self.config.get("username"),
                passwd=self.config.get("password"),
            )
        if not self.config.get("tls_implicit"):
            # 切换到安全数据连接
            ftp.prot_p()
        
        ftp.set_pasv(self.config.get("passive", True))
        self.ftp = ftp
        logger.info(f"成功连接到FTPS服务器: {host}")