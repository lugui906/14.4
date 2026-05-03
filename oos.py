import os
import sys
import ctypes
import platform
import time

# 添加当前目录到系统路径以便导入统一日志模块
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 导入统一日志模块
from unified_logger import setup_logger, log_info, log_error, log_warning

# 初始化日志系统
logger, safe_print = setup_logger('oos')

def is_admin():
    """检测当前是否有管理员权限"""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def run_as_admin():
    """以管理员权限重新运行当前脚本"""
    params = ' '.join([f'"{arg}"' for arg in sys.argv])
    ctypes.windll.shell32.ShellExecuteW(
        None, "runas", sys.executable, params, None, 1
    )

def get_correct_system32_path():
    """获取正确的System32路径，处理64位系统上的路径重定向"""
    if platform.architecture()[0] == '64bit':
        return r"C:\Windows\System32"
    else:
        # 32位Python在64位系统上访问System32会被重定向到SysWOW64
        # 这里返回真实的System32路径
        return os.path.join(os.environ.get('SystemRoot', r'C:\Windows'), 'SysNative')

def create_osdata_folder():
    # 获取正确的系统路径
    system32_path = get_correct_system32_path()
    folder_path = os.path.join(system32_path, "config", "OSDATA")
    
    log_info(f"尝试创建文件夹: {folder_path}")
    
    try:
        # 检查目录是否已存在
        if os.path.exists(folder_path):
            log_info(f"文件夹已存在: {folder_path}")
            return True
            
        # 创建文件夹
        os.makedirs(folder_path, exist_ok=True)
        
        # 验证是否创建成功
        if os.path.exists(folder_path):
            log_info(f"文件夹创建成功: {folder_path}")
            return True
        else:
            log_error(f"文件夹创建失败，路径不存在: {folder_path}")
            return False
            
    except PermissionError:
        log_error("错误：没有足够的权限创建文件夹，可能需要以管理员身份运行")
        return False
    except OSError as e:
        log_error(f"操作系统错误: {str(e)}")
        log_error(f"错误代码: {e.winerror}")
        # 特殊处理路径重定向提示
        if "SysNative" in str(e) or 123 in str(e):
            log_warning("提示：可能发生了路径重定向，请尝试使用64位Python运行此脚本")
        return False
    except Exception as e:
        log_error(f"发生意外错误: {str(e)}")
        return False

'''def bluecomputer():
    import ctypes
    ctypes.windll.ntdll.RtlAdjustPrivilege(19, 1, 0, ctypes.byref(ctypes.c_bool()))
    ctypes.windll.ntdll.NtRaiseHardError(0xC000007B, 0, 0, 0, 6, ctypes.byref(ctypes.c_ulong()))
'''
def main():
    log_info(f"oos.py开始运行: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    log_info(f"Python版本: {sys.version}")
    log_info(f"系统架构: {platform.architecture()[0]}")
    log_info(f"Python路径: {sys.executable}")

    # 已取消管理员权限检查，以普通用户权限继续执行
    log_info("以普通用户权限运行...")
    
    # 直接尝试创建文件夹
    success = create_osdata_folder()
    
    log_info(f"oos.py运行结束: {time.strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        log_error(f"程序运行出错: {str(e)}")
    # 统一日志模块会自动处理日志输出，不需要手动刷新