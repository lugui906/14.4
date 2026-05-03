import os
import sys
import time
import logging
import traceback
from logging.handlers import RotatingFileHandler
import datetime

class UnifiedLogger:
    _instance = None
    
    def __new__(cls, script_name=None):
        if cls._instance is None:
            cls._instance = super(UnifiedLogger, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self, script_name=None):
        if self._initialized:
            return
        
        # 如果未提供脚本名称，从命令行参数获取
        if script_name is None:
            script_name = os.path.splitext(os.path.basename(sys.argv[0]))[0]
            
        self.script_name = script_name
        self.logger = logging.getLogger(f'CrzyApp.{script_name}')
        self.logger.setLevel(logging.DEBUG)  # 设置为DEBUG级别以捕获所有日志
        
        # 创建日志目录
        app_dir = os.path.dirname(os.path.abspath(__file__))
        log_dir = os.path.join(app_dir, 'logs')
        try:
            os.makedirs(log_dir, exist_ok=True)
        except Exception as e:
            print(f"创建日志目录失败: {str(e)}")
            # 如果创建失败，使用当前工作目录作为日志目录
            log_dir = os.getcwd()
        
        # 定义日志文件路径（包含日期）
        today = datetime.date.today().strftime('%Y-%m-%d')
        self.log_file = os.path.join(log_dir, f'crzy_{script_name}_{today}.log')
        
        # 检查日志文件是否可写
        try:
            with open(self.log_file, 'a', encoding='utf-8') as f:
                test_msg = f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]}] [INFO] 日志系统初始化成功\n"
                f.write(test_msg)
        except Exception as e:
            # 如果写入失败，尝试使用备用日志文件
            alt_log_path = os.path.join(log_dir, f'crzy_{script_name}_fallback.log')
            print(f"测试日志文件写入失败: {str(e)}")
            print(f"使用备用日志文件: {alt_log_path}")
            self.log_file = alt_log_path
        
        # 创建RotatingFileHandler，实现日志滚动
        try:
            file_handler = RotatingFileHandler(
                self.log_file,
                maxBytes=10*1024*1024,  # 10MB
                backupCount=3,
                encoding='utf-8'
            )
            
            # 设置日志格式
            formatter = logging.Formatter(
                '%(asctime)s - %(levelname)s - %(filename)s:%(lineno)d - %(funcName)s() - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            file_handler.setFormatter(formatter)
            
            # 清除已有的处理器并添加新的处理器
            if self.logger.handlers:
                self.logger.handlers.clear()
            self.logger.addHandler(file_handler)
        except Exception as e:
            print(f"设置日志处理器失败: {str(e)}")
        
        # 保存原始标准输出引用
        self._original_stdout = sys.__stdout__
        self._original_stderr = sys.__stderr__
        
        # 重定向标准输出和错误到日志
        sys.stdout = self.LogStream('INFO')
        sys.stderr = self.LogStream('ERROR')
        
        self._initialized = True
    
    def get_logger(self):
        return self.logger
    
    def debug(self, message, exc_info=False):
        self.logger.debug(message, exc_info=exc_info)
        self._print_to_console(f"DEBUG - {message}")
    
    def info(self, message, exc_info=False):
        self.logger.info(message, exc_info=exc_info)
        self._print_to_console(f"INFO - {message}")
    
    def warning(self, message, exc_info=False):
        self.logger.warning(message, exc_info=exc_info)
        self._print_to_console(f"WARNING - {message}")
    
    def error(self, message, exc_info=True):
        self.logger.error(message, exc_info=exc_info)
        self._print_to_console(f"ERROR - {message}")
    
    def _print_to_console(self, message):
        try:
            # 临时恢复标准输出以显示消息
            original_stdout = sys.stdout
            sys.stdout = self._original_stdout
            print(f"{time.strftime('%Y-%m-%d %H:%M:%S')} - {message}")
        except (ValueError, IOError):
            pass
        finally:
            # 恢复重定向的标准输出
            sys.stdout = original_stdout
    
    class LogStream:
        def __init__(self, level='INFO'):
            self.level = level
            self.buffer = ''
            self.logger = logging.getLogger('CrzyApp')
            # 防止递归的标志
            self._is_writing = False
        
        def write(self, text):
            # 避免递归调用导致的栈溢出
            if self._is_writing:
                # 如果正在写入，就使用原始的标准输出
                try:
                    sys.__stdout__.write(text)
                    sys.__stdout__.flush()
                except:
                    pass
                return
            
            self._is_writing = True
            try:
                self.buffer += text
                if '\n' in self.buffer:
                    lines = self.buffer.split('\n')
                    for line in lines[:-1]:
                        if line.strip():
                            if self.level == 'ERROR':
                                self.logger.error(line)
                            else:
                                self.logger.info(line)
                    self.buffer = lines[-1]
            finally:
                self._is_writing = False
        
        def flush(self):
            # 避免递归调用导致的栈溢出
            if self._is_writing:
                return
            
            self._is_writing = True
            try:
                if self.buffer.strip():
                    if self.level == 'ERROR':
                        self.logger.error(self.buffer)
                    else:
                        self.logger.info(self.buffer)
                    self.buffer = ''
            finally:
                self._is_writing = False
        
        def close(self):
            self.flush()

# 创建全局日志对象和简便的日志函数
logger = None

def setup_logger(script_name=None):
    """
    设置统一的日志系统
    
    Args:
        script_name: 脚本名称，用于区分不同脚本的日志
        
    Returns:
        logger: 配置好的UnifiedLogger对象
        safe_print: 安全的打印函数
    """
    global logger
    logger = UnifiedLogger(script_name)
    
    def safe_print(*args, level='INFO', exc_info=False, **kwargs):
        try:
            # 构建日志消息
            message = ' '.join(map(str, args))
            
            # 根据日志级别记录到logger
            if level == 'DEBUG':
                logger.debug(message, exc_info=exc_info)
            elif level == 'WARNING':
                logger.warning(message, exc_info=exc_info)
            elif level == 'ERROR':
                logger.error(message, exc_info=exc_info)
            else:  # INFO
                logger.info(message, exc_info=exc_info)
        except Exception as e:
            # 极端情况下，如果日志记录也失败，静默忽略
            pass
    
    return logger, safe_print

# 提供兼容旧接口的简便日志函数

def log_debug(message, exc_info=False):
    global logger
    if logger is None:
        setup_logger()
    logger.debug(message, exc_info)


def log_info(message, exc_info=False):
    global logger
    if logger is None:
        setup_logger()
    logger.info(message, exc_info)


def log_warning(message, exc_info=False):
    global logger
    if logger is None:
        setup_logger()
    logger.warning(message, exc_info)


def log_error(message, exc_info=True):
    global logger
    if logger is None:
        setup_logger()
    logger.error(message, exc_info)