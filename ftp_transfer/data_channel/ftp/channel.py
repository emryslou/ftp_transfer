from ftp_transfer.core_lib.base import BaseChannel
import ftplib
from loguru import logger
import traceback
from typing import Any, Callable, List

logger = logger.bind(name=__package__)

class FTPChannel(BaseChannel):
    type: str = "ftp"

    def channel_init(self) -> None:
        print(f"FTP {self.name} config: {self.config}")
        logger.info(f"FTP {self.name} channel init")
        self.ftp: ftplib.FTP = ftplib.FTP(timeout=self.config.get('timeout', 30), encoding=self.config.get('encoding', 'utf-8'))
        self.ftp.set_debuglevel(0)
        self.ftp.connect(self.config["host"], self.config["port"])
        self.ftp.login(self.config["username"], self.config["password"])
        self.ftp.set_pasv(self.config.get('pasv', True))
        logger.info(f"FTP {self.name} channel connected")

    def close(self) -> None:
        self.ftp.quit()
        self.ftp.close()
        self.ftp = None
        logger.info(f"FTP {self.name} channel closed")
        super().close()

    def get_data(self, directory: str, filter_handler: Callable = None) -> List[str]:
        """
        获取FTP目录下的文件列表
        
        :param directory: 目录路径
        :return: 文件列表
        """
        file_list = []
        try:
            self.ftp.cwd(directory)
            logger.info(f"FTP {self.name} 获取目录文件列表: {directory}")
            
            # 列出目录内容
            self.ftp.retrlines('NLST', lambda line: file_list.append(line))
            
            # 过滤出文件（排除目录）
            files_only = file_list
            if not filter_handler:
                filter_handler = self.default_filter

            return filter_handler(files_only, directory)
        except Exception as e:
            error_msg = f"FTP {self.name} 获取目录 {directory} 文件列表失败: {str(e)}"
            logger.error(error_msg)
            logger.debug(traceback.format_exc())
            raise
    
    def default_filter(self, file_list: List[str], directory: str) -> List[str]:
        """
        默认文件过滤函数，过滤出非目录文件
        
        :param file_list: 文件列表
        :param directory: 目录路径
        :return: 过滤后的文件列表
        """
        return [file for file in file_list if self.file_exists(directory, file) and not self.is_directory(file)]
    
    def is_directory(self, filename: str) -> bool:
        """
        检查是否为目录
        
        :param filename: 文件名
        :return: 是否为目录
        """
        try:
            current_dir = self.ftp.pwd()
            self.ftp.cwd(filename)
            self.ftp.cwd(current_dir)
            return True
        except ftplib.error_perm:
            return False
    
    def file_exists(self, directory: str, filename: str) -> bool:
        """
        检查文件是否存在
        
        :param directory: 目录路径
        :param filename: 文件名
        :return: 文件是否存在
        """
        try:
            original_dir = self.ftp.pwd()
            self.ftp.cwd(directory)
            
            # 尝试获取文件大小，文件不存在会抛出异常
            try:
                self.ftp.size(filename)
                exists = True
            except ftplib.error_perm:
                exists = False
            
            self.ftp.cwd(original_dir)
            return exists
        except Exception as e:
            logger.error(f"FTP {self.name} 检查文件存在性时出错: {str(e)}")
            logger.debug(traceback.format_exc())
            return False
    
    def download_file(self, filename: str, local_path: str) -> bool:
        """
        从FTP服务器下载文件
        
        :param filename: 文件名
        :param local_path: 本地保存路径
        :return: 下载是否成功
        """
        try:
            logger.info(f"FTP {self.name} 下载文件: {filename} -> {local_path}")
            with open(local_path, 'wb') as f:
                self.ftp.retrbinary(f'RETR {filename}', f.write)
            logger.info(f"FTP {self.name} 文件下载成功: {filename} -> {local_path}")
            return True
        except Exception as e:
            error_msg = f"FTP {self.name} 下载文件失败 {filename}: {str(e)}"
            logger.error(error_msg)
            logger.debug(traceback.format_exc())
            
            # 清理失败的下载文件
            if os.path.exists(local_path):
                try:
                    os.remove(local_path)
                except Exception as e2:
                    logger.warning(f"FTP {self.name} 清理临时文件失败: {str(e2)}")
            
            return False

    def upload_file(self, local_path: str, remote_filename: str) -> bool:
        """
        上传文件到FTP服务器
        
        :param local_path: 本地文件路径
        :param remote_filename: 远程文件名
        :return: 上传是否成功
        """
        try:
            logger.info(f"FTP {self.name} 上传文件: {local_path} -> {remote_filename}")
            with open(local_path, 'rb') as f:
                self.ftp.storbinary(f'STOR {remote_filename}', f)
            logger.info(f"FTP {self.name} 文件上传成功: {remote_filename}")
            return True
        except Exception as e:
            error_msg = f"FTP {self.name} 上传文件失败 {remote_filename}: {str(e)}"
            logger.error(error_msg)
            logger.debug(traceback.format_exc())
            return False

    def move_remote_file(self, source_filename: str, dest_filename: str) -> bool:
        """
        在FTP服务器上移动或重命名文件
        
        :param source_filename: 源文件名
        :param dest_filename: 目标文件名
        :return: 移动是否成功
        """
        try:
            logger.info(f"FTP {self.name} 移动文件: {source_filename} -> {dest_filename}")
            self.ftp.rename(source_filename, dest_filename)
            logger.info(f"FTP {self.name} 文件移动成功: {source_filename} -> {dest_filename}")
            return True
        except Exception as e:
            error_msg = f"FTP {self.name} 移动文件失败 {source_filename} -> {dest_filename}: {str(e)}"
            logger.error(error_msg)
            logger.debug(traceback.format_exc())
            return False

    def put_data(self, local_path: str, remote_filename: str, *args, **kwargs) -> Any:
        return self.upload_file(local_path, remote_filename)
