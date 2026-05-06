import os
import ftplib
from tkinter import N
import traceback
import os
from typing import List, Dict, Optional, Union
from ftp_transfer.logger import logger
import paramiko  # 新增：导入paramiko库以支持SFTP
import datetime  # 新增：导入datetime库以支持时间处理
from zoneinfo import ZoneInfo
from ftp_transfer.utils import os_system_check

zone_info = ZoneInfo("Asia/Shanghai")

def connect_ftp(
    host: str, 
    user: str, 
    password: str, 
    port: int = 21, 
    encoding: str = 'utf-8',
    use_ftps: bool = False,
    tls_implicit: bool = False,
    tls_verify: bool = True,
    use_passive: bool = True,
) -> Union[ftplib.FTP, ftplib.FTP_TLS]:
    """
    连接到FTP或FTPS服务器
    
    :param host: FTP/FTPS服务器主机名或IP地址
    :param user: 用户名
    :param password: 密码
    :param port: 端口号，默认为21
    :param encoding: 编码格式，默认为utf-8
    :param use_ftps: 是否使用FTPS加密连接，默认为False
    :param tls_implicit: 是否使用隐式TLS（通常使用端口990），默认为False
    :param tls_verify: 是否验证服务器证书，默认为True
    :return: FTP或FTP_TLS连接对象
    :raises: 连接失败时抛出异常
    """
    try:
        if use_ftps:
            # 使用FTPS连接
            logger.info(f"连接到FTPS服务器: {host}:{port}")
            if tls_implicit:
                # 隐式TLS连接
                ftp = ftplib.FTP_TLS()
                ftp.encoding = encoding
                ftp.connect(host, port, timeout=30)
                ftp.login(user, password)
                # 对于隐式TLS，通常不需要显式调用prot_p()
            else:
                # 显式TLS连接（默认）
                ftp = ftplib.FTP_TLS()
                ftp.encoding = encoding
                ftp.connect(host, port, timeout=30)
                ftp.login(user, password)
                # 切换到安全数据连接
                ftp.prot_p()
            logger.info(f"成功连接到FTPS服务器: {host}")
        else:
            # 使用普通FTP连接
            ftp = ftplib.FTP(encoding=encoding)
            logger.info(f"连接到FTP服务器: {host}:{port}")
            ftp.connect(host, port, timeout=30)
            logger.info(f"登录到FTP服务器: {user}")
            ftp.login(user, password)
            logger.info(f"成功连接到FTP服务器: {host}") 
        
        # 设置被动模式
        ftp.set_pasv(use_passive)
        return ftp
    except Exception as e:
        conn_type = "FTPS" if use_ftps else "FTP"
        error_msg = f"连接{conn_type}服务器失败 {host}:{port}: {str(e)}"
        logger.error(error_msg)
        logger.error(traceback.format_exc())
        raise

def get_file_list(ftp: ftplib.FTP, directory: str, root_path: str = None, recursive_deep: int = 10) -> List[str]:
    """
    获取FTP目录中的文件列表
    
    :param ftp: FTP连接对象
    :param directory: 目录路径
    :param root_path: 根路径，默认为 None
    :param recursive_deep: 递归深度，默认为 10
    :return: 文件列表
    """
    file_list = []
    try:
        if os_system_check():
            directory = directory.replace('\\', '/')
        ftp.cwd(directory)
        logger.info(f"获取目录文件列表: {directory}")
        
        # 列出目录内容
        ftp.retrlines('NLST', lambda line: file_list.append(line))
        
        # 过滤出文件（排除目录）
        files_only = []
        for filename in file_list:
            logger.info(f"检查文件: {filename} at {directory}")
            # 检查是否为目录
            is_dir = is_directory(ftp, os.path.join(directory, filename))
            if not is_dir:
                files_only.append(os.path.join(directory, filename))
            else:
                try:
                    if recursive_deep <= 0:
                        logger.info(f"递归深度 {recursive_deep} 已到最大，跳过目录 {os.path.join(directory, filename)}")
                        continue
                    if root_path is None:
                        root_path = directory
                    root_path = os.path.join(root_path, filename)
                    logger.info(f"递归目录: {root_path}")
                    files_only.extend([
                        os.path.join(root_path, f) for f in get_file_list(ftp, os.path.join(directory, filename), root_path, recursive_deep - 1)
                    ])
                except Exception as e:
                    logger.error(f"获取目录 {os.path.join(directory, filename)} 文件列表失败: {str(e)}")
                    continue
        
        logger.info(f"在目录 {directory} 中找到 {len(files_only)} 个文件")
        return files_only
    except Exception as e:
        error_msg = f"获取文件列表失败: {str(e)}"
        logger.error(error_msg)
        logger.error(traceback.format_exc())
        raise

def is_directory(ftp: ftplib.FTP, filename: str) -> bool:
    """
    检查是否为目录
    
    :param ftp: FTP连接对象
    :param filename: 文件名
    :return: 是否为目录
    """
    try:
        current_dir = ftp.pwd()
        if os_system_check():
            filename = filename.replace('\\', '/')
        ftp.cwd(filename)
        ftp.cwd(current_dir)
        logger.info(f"检查目录: {filename} 是目录")
        return True
    except ftplib.error_perm:
        logger.info(f"检查目录: {filename} 不是目录")
        return False

def file_exists(ftp: ftplib.FTP, directory: str, filename: str) -> bool:
    """
    检查文件是否存在
    
    :param ftp: FTP连接对象
    :param directory: 目录路径
    :param filename: 文件名
    :return: 文件是否存在
    """
    try:
        original_dir = ftp.pwd()
        ftp.cwd(directory)
        
        # 尝试获取文件大小，文件不存在会抛出异常
        try:
            # 直接切换到二进制模式(IMAGE模式)，不尝试获取当前模式，避免TYPE命令不支持的问题
            ftp.voidcmd('TYPE I')
            
            # 尝试获取文件大小
            ftp.size(filename)
            logger.info(f"检查文件: {filename} 存在")
            exists = True
        except ftplib.error_perm as e:
            exists = False
            logger.info(f"检查文件: {filename} 不存在, 目录: {directory}, error: {e}")
        except Exception as inner_e:
            exists = False
            logger.error(f"获取文件大小时出错: {str(inner_e)}")
        
        ftp.cwd(original_dir)
        return exists
    except Exception as e:
        logger.error(f"检查文件存在性时出错: {str(e)}")
        logger.error(traceback.format_exc())
        return False

def download_file(ftp: ftplib.FTP, filename: str, local_path: str) -> bool:
    """
    从FTP服务器下载文件
    
    :param ftp: FTP连接对象
    :param filename: 文件名
    :param local_path: 本地保存路径
    :return: 下载是否成功
    """
    try:
        logger.info(f"下载文件: {filename} -> {local_path}")
        os.makedirs(os.path.dirname(local_path), exist_ok=True)
        with open(local_path, 'wb') as f:
            if os_system_check():
                filename = filename.replace('\\', '/')
            ftp.retrbinary(f'RETR {filename}', f.write)
        logger.info(f"文件下载成功: {filename}")
        return True
    except Exception as e:
        error_msg = f"下载文件失败 {filename}: {str(e)}"
        logger.error(error_msg)
        logger.error(traceback.format_exc())
        
        # 清理失败的下载文件
        if os.path.exists(local_path):
            try:
                os.remove(local_path)
            except Exception as e2:
                logger.warning(f"清理临时文件失败: {str(e2)}")
        
        return False

def upload_file(ftp: ftplib.FTP, local_path: str, remote_filename: str) -> bool:
    """
    上传文件到FTP服务器
    
    :param ftp: FTP连接对象
    :param local_path: 本地文件路径
    :param remote_filename: 远程文件名
    :return: 上传是否成功
    """
    try:
        logger.info(f"上传文件: {local_path} -> {remote_filename}")
        os.makedirs(os.path.dirname(local_path), exist_ok=True)
        if os_system_check():
            remote_filename = remote_filename.replace('\\', '/')
        try:
            ftp.cwd(os.path.dirname(remote_filename))
        except ftplib.all_errors as e:
            logger.warning(f"切换到目录 {os.path.dirname(remote_filename)} 失败: {e}")
            logger.warning(traceback.format_exc())
            # 尝试创建目录
            logger.info(f"尝试创建目录 {os.path.dirname(remote_filename)}")
            try:
                ftp.mkd(os.path.dirname(remote_filename))
                logger.info(f"目录 {os.path.dirname(remote_filename)} 创建成功")
            except ftplib.error_perm as e:
                logger.warning(f"尝试创建目录 {os.path.dirname(remote_filename)} 失败: {e}")
                logger.warning(traceback.format_exc())
                raise e
        
        with open(local_path, 'rb') as f:
            ftp.storbinary(f'STOR {remote_filename}', f)
        logger.info(f"文件上传成功: {remote_filename}")
        return True
    except Exception as e:
        error_msg = f"上传文件失败 {remote_filename}: {str(e)}"
        logger.error(error_msg)
        logger.error(traceback.format_exc())
        return False

def move_remote_file(ftp: ftplib.FTP, source_filename: str, dest_filename: str) -> bool:
    """
    在FTP服务器上移动或重命名文件
    
    :param ftp: FTP连接对象
    :param source_filename: 源文件名
    :param dest_filename: 目标文件名
    :return: 移动是否成功
    """
    try:
        logger.info(f"移动文件: {source_filename} -> {dest_filename}")
        if os_system_check():
            source_filename = source_filename.replace('\\', '/')
            dest_filename = dest_filename.replace('\\', '/')

        old_path = ftp.pwd()
        try:
            ftp.cwd(os.path.dirname(dest_filename))
            ftp.cwd(old_path)     
        except ftplib.all_errors as e:
            logger.warning(f"切换到目录 {os.path.dirname(source_filename)} 失败: {e}")
            logger.warning(traceback.format_exc())
            try:
                ftp.mkd(os.path.dirname(dest_filename))
                logger.info(f"目录 {os.path.dirname(dest_filename)} 创建成功")
            except ftplib.error_perm as e2:
                logger.warning(f"尝试创建目录 {os.path.dirname(dest_filename)} 失败: {e2}")
                logger.warning(traceback.format_exc())
                raise e2
        
        ftp.rename(source_filename, dest_filename)
        logger.info(f"文件移动成功: {source_filename} -> {dest_filename}")
        return True
    except Exception as e:
        error_msg = f"移动文件失败 {source_filename} -> {dest_filename}: {str(e)}"
        logger.error(error_msg)
        logger.error(traceback.format_exc())
        return False

def connect_sftp(
    host: str, 
    user: str, 
    password: Optional[str] = None, 
    port: int = 22, 
    key_file: Optional[str] = None,
    passphrase: Optional[str] = None,
    ignore_known_hosts: bool = False,
) -> paramiko.SFTPClient:
    """
    连接到SFTP服务器
    
    :param host: SFTP服务器主机名或IP地址
    :param user: 用户名
    :param password: 密码（如果使用密码认证）
    :param port: 端口号，默认为22
    :param key_file: SSH私钥文件路径（如果使用密钥认证）
    :param passphrase: 私钥密码（如果私钥有密码）
    :param ignore_known_hosts: 是否忽略known_hosts检查，默认为False
    :return: SFTP客户端对象
    :raises: 连接失败时抛出异常
    """
    try:
        logger.info(f"连接到SFTP服务器: {host}:{port}")
        # 创建SSH客户端
        ssh_client = paramiko.SSHClient()
        if ignore_known_hosts:
            # 不加载系统host keys，也不保存新的host keys
            logger.info("忽略known_hosts检查")
            ssh_client.load_system_host_keys(filename=None)  # 不加载任何host keys
            # 创建一个接受所有主机密钥的策略
            class AcceptAllPolicy(paramiko.MissingHostKeyPolicy):
                def missing_host_key(self, client, hostname, key):
                    logger.warning(f"接受未知主机密钥: {hostname}")
                    pass  # 接受所有主机密钥，不做任何验证
            ssh_client.set_missing_host_key_policy(AcceptAllPolicy())
        else:
            # 尝试加载系统host keys
            try:
                ssh_client.load_system_host_keys()
                logger.info("已加载系统host keys")
            except Exception as e:
                logger.warning(f"无法加载系统host keys: {str(e)}")
            
            # 自动添加未知主机密钥（默认策略）
            ssh_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            logger.info("设置自动添加未知主机密钥策略")
        
        # 连接服务器
        auth_methods = []
        
        # 如果提供了密钥文件，首先尝试密钥认证
        if key_file:
            try:
                # 使用密钥认证
                logger.info(f"使用密钥文件 {key_file} 连接到SFTP服务器")
                key = paramiko.RSAKey.from_private_key_file(key_file, password=passphrase) if passphrase \
                    else paramiko.RSAKey.from_private_key_file(key_file)
                ssh_client.connect(hostname=host, port=port, username=user, pkey=key, 
                                 look_for_keys=False, allow_agent=False, timeout=10)
                auth_methods.append("key")
            except Exception as key_error:
                logger.warning(f"密钥认证失败: {str(key_error)}")
                if not password:  # 如果没有提供密码，直接抛出异常
                    raise Exception(f"密钥认证失败: {str(key_error)}")
        
        # 如果密钥认证失败或没有提供密钥，尝试密码认证
        if password and not auth_methods:
            try:
                # 使用密码认证
                logger.info(f"使用密码连接到SFTP服务器")
                ssh_client.connect(hostname=host, port=port, username=user, password=password, 
                                 look_for_keys=False, allow_agent=False, timeout=10)
                auth_methods.append("password")
            except Exception as pwd_error:
                logger.warning(f"密码认证失败: {str(pwd_error)}")
        
        # 检查是否有成功的认证方法
        if not auth_methods:
            # 收集所有认证错误信息
            auth_errors = []
            if key_file:
                auth_errors.append(f"密钥认证失败")
            if password:
                auth_errors.append(f"密码认证失败")
            
            # 抛出异常，包含更具体的信息
            error_msg = "所有认证方法都失败了：" + ", ".join(auth_errors)
            if key_file and not password:
                error_msg += "\n提示: 请确认私钥文件是否正确，以及是否需要提供密钥密码(passphrase)"
            elif password and not key_file:
                error_msg += "\n提示: 服务器可能只支持公钥认证，需要提供有效的私钥文件(key_file)"
            else:
                error_msg += "\n提示: 请检查服务器配置，可能只支持特定类型的认证，如'publickey'"
            
            raise Exception(error_msg)
        
        # 创建SFTP客户端
        sftp_client = ssh_client.open_sftp()
        logger.info(f"成功连接到SFTP服务器: {host}，使用的认证方式: {', '.join(auth_methods)}")
        return sftp_client
    except Exception as e:
        error_msg = f"连接SFTP服务器失败 {host}:{port}: {str(e)}"
        logger.error(error_msg)
        logger.error(traceback.format_exc())
        
        # 根据不同的错误类型提供更详细的提示
        error_str = str(e).lower()
        if 'not found in known_hosts' in error_str:
            raise Exception(f"{error_msg}\n提示: 可以尝试设置ignore_known_hosts=True参数来忽略known_hosts检查")
        elif 'bad authentication type' in error_str or 'allowed types' in error_str:
            # 服务器只允许特定类型的认证，通常是'publickey'
            raise Exception(f"{error_msg}\n提示: 服务器只允许特定类型的认证。请检查服务器配置，可能需要提供有效的私钥文件(key_file)进行认证。\n\n解决方案:\n1. 确认SFTP服务器是否只支持公钥认证\n2. 如果是，请获取有效的私钥文件，并使用key_file参数指定私钥路径\n3. 如果私钥有密码保护，请提供passphrase参数")
        elif 'permission denied' in error_str or 'access denied' in error_str:
            raise Exception(f"{error_msg}\n提示: 认证被拒绝。请检查用户名、密码或密钥文件是否正确。")
        elif 'connection refused' in error_str:
            raise Exception(f"{error_msg}\n提示: 连接被拒绝。请检查服务器地址、端口是否正确，以及服务器是否允许连接。")
        elif 'timed out' in error_str:
            raise Exception(f"{error_msg}\n提示: 连接超时。请检查网络连接和服务器是否可达。")
        
        # 其他错误直接抛出
        raise

def get_sftp_file_list(sftp: paramiko.SFTPClient, directory: str, root_path: str = None, recursive_deep: int = 10) -> List[str]:
    """
    获取SFTP目录中的文件列表
    
    :param sftp: SFTP客户端对象
    :param directory: 目录路径
    :param root_path: 根路径，用于相对路径转换
    :param recursive_deep: 递归深度，默认10层
    :return: 文件列表
    """
    file_list = []
    try:
        if os_system_check():
            directory = directory.replace('\\', '/')
        logger.info(f"获取SFTP目录文件列表: {directory}")
        
        # 列出目录内容
        for item in sftp.listdir_attr(directory):
            # 只添加文件（排除目录）
            if not item.st_mode & 0o40000:  # 0o40000 表示目录
                file_list.append(os.path.join(directory, item.filename))
                logger.info(f"找到文件: {os.path.join(directory, item.filename)}")
            else:
                if recursive_deep <= 0:
                    logger.info(f"递归深度已到最大: {recursive_deep}，跳过目录 {os.path.join(directory, item.filename)}")
                    continue
                if root_path is None:
                    root_path = directory
                file_list.extend(get_sftp_file_list(sftp, os.path.join(directory, item.filename), root_path, recursive_deep - 1))
            
        
        logger.info(f"在SFTP目录 {directory} 中找到 {len(file_list)} 个文件")
        return file_list
    except Exception as e:
        error_msg = f"获取SFTP文件 {directory} 列表失败: {str(e)}"
        logger.error(error_msg)
        logger.error(traceback.format_exc())
        raise

def sftp_file_exists(sftp: paramiko.SFTPClient, directory: str, filename: str) -> bool:
    """
    检查SFTP服务器上文件是否存在
    
    :param sftp: SFTP客户端对象
    :param directory: 目录路径
    :param filename: 文件名
    :return: 文件是否存在
    """
    try:
        file_path = os.path.join(directory, filename).replace('\\', '/')
        # 尝试获取文件属性，如果文件不存在会抛出异常
        sftp.stat(file_path)
        logger.info(f"SFTP文件存在: {file_path}")
        return True
    except FileNotFoundError:
        logger.info(f"SFTP文件不存在: {file_path}")
        return False
    except Exception as e:
        logger.error(f"检查SFTP文件存在性时出错: {str(e)}")
        logger.error(traceback.format_exc())
        return False

def sftp_download_file(sftp: paramiko.SFTPClient, filename: str, local_path: str, directory: str = ".") -> bool:
    """
    从SFTP服务器下载文件
    
    :param sftp: SFTP客户端对象
    :param filename: 文件名
    :param local_path: 本地保存路径
    :param directory: 远程目录路径，默认为当前目录
    :return: 下载是否成功
    """
    try:
        remote_path = os.path.join(directory, filename)
        if os_system_check():
            remote_path = remote_path.replace('\\', '/')
        logger.info(f"从SFTP下载文件: {remote_path} -> {local_path}")
        os.makedirs(os.path.dirname(local_path), exist_ok=True)
        sftp.get(remote_path, local_path)
        logger.info(f"SFTP文件下载成功: {remote_path}")
        return True
    except Exception as e:
        error_msg = f"下载SFTP文件失败 {remote_path}: {str(e)}"
        logger.error(error_msg)
        logger.error(traceback.format_exc())
        
        # 清理失败的下载文件
        if os.path.exists(local_path):
            try:
                os.remove(local_path)
            except Exception as e2:
                logger.warning(f"清理临时文件失败: {str(e2)}")
        
        return False

def sftp_upload_file(sftp: paramiko.SFTPClient, local_path: str, remote_filename: str, directory: str = ".") -> bool:
    """
    上传文件到SFTP服务器
    
    :param sftp: SFTP客户端对象
    :param local_path: 本地文件路径
    :param remote_filename: 远程文件名
    :param directory: 远程目录路径，默认为当前目录
    :return: 上传是否成功
    """
    try:
        remote_path = os.path.join(directory, remote_filename)
        if os_system_check():
            remote_path = remote_path.replace('\\', '/')
        logger.info(f"上传文件到SFTP: {local_path} -> {remote_path}")
        try:
            sftp.stat(os.path.dirname(remote_path))
        except FileNotFoundError:
            # 目录不存在，创建目录
            logger.info(f"远程目录不存在，创建目录: {os.path.dirname(remote_path)}")
            try:
                sftp.mkdir(os.path.dirname(remote_path), mode=0o755)
            except Exception as e1:
                logger.error(f"创建远程目录失败: {os.path.dirname(remote_path)}")
                logger.error(traceback.format_exc())
                return e1
        logger.info(f"创建远程目录: {os.path.dirname(remote_path)}")
        sftp.put(local_path, remote_path)
        logger.info(f"SFTP文件上传成功: {remote_path}")
        return True
    except Exception as e:
        error_msg = f"上传SFTP文件失败 {remote_path}: {str(e)}"
        logger.error(error_msg)
        logger.error(traceback.format_exc())
        return False

def sftp_move_remote_file(sftp: paramiko.SFTPClient, source_filename: str, dest_filename: str, source_dir: str = ".", dest_dir: str = ".") -> bool:
    """
    在SFTP服务器上移动或重命名文件
    
    :param sftp: SFTP客户端对象
    :param source_filename: 源文件名
    :param dest_filename: 目标文件名
    :param source_dir: 源文件所在目录，默认为当前目录
    :param dest_dir: 目标文件所在目录，默认为当前目录
    :return: 移动是否成功
    """
    try:
        source_path = os.path.join(source_dir, source_filename)
        dest_path = os.path.join(dest_dir, dest_filename)
        if os_system_check():
            source_path = source_path.replace('\\', '/')
            dest_path = dest_path.replace('\\', '/')
        
        logger.info(f"移动SFTP文件: {source_path} -> {dest_path}")
        sftp.rename(source_path, dest_path)
        logger.info(f"SFTP文件移动成功: {source_path} -> {dest_path}")
        return True
    except Exception as e:
        error_msg = f"移动SFTP文件失败 {source_path} -> {dest_path}: {str(e)}"
        logger.error(error_msg)
        logger.error(traceback.format_exc())
        return False

def close_sftp(sftp: paramiko.SFTPClient) -> None:
    """
    关闭SFTP连接
    
    :param sftp: SFTP客户端对象
    """
    try:
        # 直接关闭SFTP连接，paramiko会自动处理底层连接的关闭
        sftp.close()
        logger.info("SFTP连接已关闭")
    except Exception as e:
        logger.warning(f"关闭SFTP连接时出错: {str(e)}")
        logger.error(traceback.format_exc())


def get_file_modification_time(ftp: ftplib.FTP, directory: str, filename: str) -> Optional[datetime.datetime]:
    """
    获取FTP服务器上文件的修改时间
    
    :param ftp: FTP连接对象
    :param directory: 目录路径
    :param filename: 文件名
    :return: 文件的修改时间，如果失败则返回None
    """
    result = None
    original_dir = None
    try:
        original_dir = ftp.pwd()
        ftp.cwd(directory)
        
        # 使用MDTM命令获取文件修改时间
        # 注意：MDTM命令可能不被所有FTP服务器支持
        try:
            mdtm_response = ftp.sendcmd(f'MDTM {filename}')
            # 响应格式通常是 "213 YYYYMMDDHHMMSS"
            if mdtm_response.startswith('213'):
                timestamp_str = mdtm_response[4:18]  # 提取时间戳部分
                # 解析时间戳，格式为：YYYYMMDDHHMMSS
                year = int(timestamp_str[0:4])
                month = int(timestamp_str[4:6])
                day = int(timestamp_str[6:8])
                hour = int(timestamp_str[8:10])
                minute = int(timestamp_str[10:12])
                second = int(timestamp_str[12:14])
                
                result = datetime.datetime(year, month, day, hour, minute, second, tzinfo=zone_info)
        except ftplib.error_perm:
            logger.warning(f"无法获取文件 {filename} 的修改时间，服务器不支持MDTM命令")
    except Exception as e:
        logger.error(f"获取文件修改时间时出错: {str(e)}")
        logger.error(traceback.format_exc())
    finally:
        # 确保在所有路径中都能回到原始目录
        if original_dir:
            try:
                ftp.cwd(original_dir)
            except Exception:
                # 如果回到原始目录失败，记录警告但不影响函数结果
                logger.warning(f"无法回到原始目录 {original_dir}")
        return result

def get_file_creation_time(ftp: ftplib.FTP, directory: str, filename: str) -> Optional[datetime.datetime]:
    """
    获取FTP服务器上文件的创建时间
    
    注意：标准FTP协议没有直接获取文件创建时间的命令。此函数尝试通过多种方式获取：
    1. 首先尝试使用MLST命令（如果服务器支持）
    2. 然后尝试使用STAT命令解析输出
    3. 如果都不可用，将返回修改时间作为备选
    
    :param ftp: FTP连接对象
    :param directory: 目录路径
    :param filename: 文件名
    :return: 文件的创建时间，如果失败则返回None
    """
    try:
        original_dir = ftp.pwd()
        ftp.cwd(directory)
        
        # 方法1: 尝试使用MLST命令获取文件创建时间（如果服务器支持）
        try:
            # 发送MLST命令，响应通常包含创建时间信息
            mlst_response = ftp.sendcmd(f'MLST {filename}')
            
            # 解析MLST响应，寻找创建时间字段
            # 响应格式可能类似于: 250-Start of list for filename
            #                       modify=20230101000000;create=20221231000000;... filename
            #                       250 End of list
            
            for line in mlst_response.split('\n'):
                line = line.strip()
                # 查找包含create=的行
                if 'create=' in line:
                    # 提取创建时间信息
                    create_time_str = None
                    parts = line.split(';')
                    for part in parts:
                        if part.startswith('create='):
                            create_time_str = part[7:21]  # 提取时间戳部分 YYYYMMDDHHMMSS
                            break
                    
                    if create_time_str:
                        # 解析时间戳
                        year = int(create_time_str[0:4])
                        month = int(create_time_str[4:6])
                        day = int(create_time_str[6:8])
                        hour = int(create_time_str[8:10])
                        minute = int(create_time_str[10:12])
                        second = int(create_time_str[12:14])
                        
                        ftp.cwd(original_dir)
                        return datetime.datetime(year, month, day, hour, minute, second, tzinfo=zone_info)
        except ftplib.error_perm:
            logger.warning(f"无法使用MLST命令获取文件 {filename} 的创建时间，服务器可能不支持此命令")
        
        # 方法2: 尝试使用STAT命令获取信息
        try:
            # 发送STAT命令获取文件状态
            stat_lines = []
            ftp.retrlines(f'STAT {filename}', stat_lines.append)
            
            # 解析STAT响应，寻找可能包含创建时间的行
            # 注意：STAT输出格式因服务器而异，这里只尝试基本解析
            for line in stat_lines:
                # 例如: "Size: 1024       Created: 01-Jan-2023 12:00:00"
                if 'Created:' in line or '创建时间:' in line:
                    # 尝试从行中提取日期时间信息
                    try:
                        # 假设格式为 "01-Jan-2023 12:00:00"
                        time_str = line.split('Created:')[-1].strip() if 'Created:' in line else line.split('创建时间:')[-1].strip()
                        # 尝试解析常见的日期格式
                        try:
                            # 格式: 01-Jan-2023 12:00:00
                            dt = datetime.datetime.strptime(time_str.split()[0], '%d-%b-%Y')
                            time_part = time_str.split()[1].split(':')
                            hour = int(time_part[0])
                            minute = int(time_part[1])
                            second = int(time_part[2]) if len(time_part) > 2 else 0
                            result = datetime.datetime(dt.year, dt.month, dt.day, hour, minute, second, tzinfo=zone_info)
                            ftp.cwd(original_dir)
                            return result
                        except ValueError:
                            # 尝试其他格式
                            pass
                    except Exception:
                        # 解析失败，继续尝试
                        continue
        except ftplib.error_perm:
            logger.warning(f"无法使用STAT命令获取文件 {filename} 的详细信息")
        
        # 方法3: 如果无法获取创建时间，返回修改时间作为备选
        logger.info(f"无法直接获取文件 {filename} 的创建时间，返回修改时间作为备选")
        mod_time = get_file_modification_time(ftp, '.', filename)  # 使用当前目录('.')因为我们已经切换到了正确目录
        
        ftp.cwd(original_dir)
        return mod_time
    except Exception as e:
        logger.error(f"获取文件创建时间时出错: {str(e)}")
        logger.error(traceback.format_exc())
        return None


def get_sftp_file_info(sftp: paramiko.SFTPClient, directory: str, filename: str) -> Optional[Dict]:
    """
    获取SFTP服务器上文件的信息，包括修改时间和创建时间
    
    :param sftp: SFTP客户端对象
    :param directory: 目录路径
    :param filename: 文件名
    :return: 包含文件信息的字典，如果失败则返回None
    """
    try:
        full_path = os.path.join(directory, filename)
        stat = sftp.stat(full_path)
        
        file_info = {
            'filename': filename,
            'size': stat.st_size,
            'modified_time': datetime.datetime.fromtimestamp(stat.st_mtime, tz=zone_info),
            'created_time': datetime.datetime.fromtimestamp(stat.st_ctime, tz=zone_info) if hasattr(stat, 'st_ctime') else None
        }
        
        return file_info
    except Exception as e:
        logger.error(f"获取SFTP文件信息时出错: {str(e)}")
        logger.error(traceback.format_exc())
        return None