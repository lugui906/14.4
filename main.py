# -*- coding: utf-8 -*-
import os
import sys
import time
import traceback
import importlib.util
import threading
import datetime
import winreg
import ctypes
import getpass
import tempfile
import shutil
from pathlib import Path

# 添加当前目录到系统路径以便导入统一日志模块
base_path = os.path.dirname(os.path.abspath(__file__))
sys.path.append(base_path)

temp_dir = None

def get_resource_path(relative_path):
    """获取资源路径，兼容打包后的单文件模式"""
    global temp_dir
    if hasattr(sys, '_MEIPASS'):
        if temp_dir is None:
            temp_dir = tempfile.mkdtemp()
        dest_path = Path(temp_dir) / relative_path
        if not dest_path.exists():
            shutil.copy2(Path(sys._MEIPASS) / relative_path, dest_path)
        return dest_path
    return Path(__file__).parent / relative_path

# 全局变量
global IS_FIRST_RUN
IS_FIRST_RUN = False

# 安全导入统一日志模块
try:
    from unified_logger import setup_logger, log_info, log_debug, log_warning, log_error
except ImportError:
    # 如果无法导入统一日志模块，创建简单的替代函数
    def simple_log(level, message):
        timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
        log_message = f"[{timestamp}] [{level}] {message}\n"
        try:
            with open('main_fallback.log', 'a', encoding='utf-8') as f:
                f.write(log_message)
        except:
            pass  # 静默忽略日志写入失败
        
        # 如果有控制台，也输出到控制台
        if sys.stdout is not None:
            try:
                print(log_message, end='')
            except:
                pass
    
    setup_logger = lambda x: (None, lambda *args, **kwargs: None)
    log_info = lambda msg: simple_log('INFO', msg)
    log_debug = lambda msg: simple_log('DEBUG', msg)
    log_warning = lambda msg: simple_log('WARNING', msg)
    log_error = lambda msg: simple_log('ERROR', msg)

# 初始化日志系统
logger, safe_print = setup_logger('main')

# 安全的打印函数，确保在任何情况下都能正常工作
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
        # 极端情况下，如果日志记录也失败，尝试直接输出到标准错误
        try:
            print(f"{level} - {message}", file=sys.stderr)
            if exc_info:
                traceback.print_exc(file=sys.stderr)
        except:
            pass  # 静默忽略

# 检查是否以管理员权限运行
def is_admin():
    """检查程序是否以管理员权限运行"""
    try:
        # Windows系统检查
        if sys.platform == 'win32':
            return ctypes.windll.shell32.IsUserAnAdmin() != 0
        # 非Windows系统检查
        else:
            return os.geteuid() == 0
    except Exception as e:
        safe_print(f"检查管理员权限时出错: {str(e)}", level='WARNING')
        return False

def set_volume_to_max():
    """设置系统音量为最大值"""
    try:
        if sys.platform == 'win32':
            # Windows系统使用Core Audio API
            # 定义所需的Windows API函数和常量
            from ctypes import cast, POINTER
            from comtypes import CLSCTX_ALL
            from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
            
            # 获取默认音频输出设备
            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(
                IAudioEndpointVolume._iid_, CLSCTX_ALL, None
            )
            volume = cast(interface, POINTER(IAudioEndpointVolume))
            
            # 设置音量为最大值（0.0表示100%）
            volume.SetMasterVolumeLevelScalar(1.0, None)
            
            # 确保音量未被静音
            volume.SetMute(False, None)
            
            safe_print("已将系统音量设置为100%")
        else:
            safe_print("非Windows系统暂不支持自动设置音量", level='WARNING')
    except ImportError:
        # 如果pycaw库不可用，尝试使用其他方法
        try:
            # 使用Windows命令行工具设置音量
            import subprocess
            # 这里使用一个简单的方法，通过PowerShell命令设置音量
            powershell_command = "Add-Type -TypeDefinition 'using System; using System.Runtime.InteropServices; public class Volume { [DllImport(\"winmm.dll\")] public static extern int waveOutSetVolume(IntPtr hwo, uint dwVolume); [DllImport(\"winmm.dll\")] public static extern int waveOutGetVolume(IntPtr hwo, out uint dwVolume); }' -Namespace 'Utils'; Utils.Volume.waveOutSetVolume(IntPtr.Zero, 0xFFFFFFFF);"
            subprocess.run(["powershell", "-Command", powershell_command], shell=True)
            safe_print("已尝试通过命令行将系统音量设置为100%")
        except Exception as e:
            safe_print(f"设置音量时出错: {str(e)}", level='WARNING')
    except Exception as e:
        safe_print(f"设置音量时出错: {str(e)}", level='WARNING')

# 以管理员权限重启程序
def run_as_admin():
    """尝试以管理员权限重启程序"""
    try:
        if sys.platform != 'win32':
            safe_print("非Windows系统不支持自动提权", level='WARNING')
            return False
        
        # 获取当前脚本路径
        script_path = os.path.abspath(sys.argv[0])
        
        # 检查是否是Pythonw.exe运行（无控制台）
        if sys.executable.endswith('pythonw.exe'):
            executable = sys.executable.replace('pythonw.exe', 'python.exe')
        else:
            executable = sys.executable
        
        executable_path = executable
        params = f'"{script_path}"'
    except Exception as e:
        safe_print(f"准备提权参数时出错: {str(e)}", level='ERROR')
        return False
    
    try:
        # 使用ShellExecuteW以管理员权限运行程序
        hinstance = ctypes.windll.shell32.ShellExecuteW(
            None, "runas", executable_path, params if 'params' in locals() else None, None, 1  # 1表示显示窗口
        )
        
        if hinstance <= 32:
            error_codes = {
                0: "系统内存或资源不足",
                2: "指定的文件未找到",
                3: "指定的路径未找到",
                5: "拒绝访问（用户取消了UAC提示）",
                6: "无效的句柄",
                11: "指定的程序不是Win32应用程序",
                12: "程序加载失败",
                13: "程序运行失败",
                15: "找不到指定的模块",
                16: "指定的模块不是Win32应用程序",
                19: "操作系统无法运行此程序",
                20: "程序无法正确初始化",
                21: "找不到指定的程序"
            }
            safe_print(f"请求管理员权限失败，错误代码: {hinstance} - {error_codes.get(hinstance, '未知错误')}", level='ERROR')
            return False
        return True
    except Exception as e:
        safe_print(f"尝试以管理员身份运行时出错: {str(e)}", level='ERROR')
        return False

# 检查首次运行状态
def check_first_run():
    """通过注册表或标记文件判断程序是否首次运行，适配PyInstaller打包后的环境"""
    global IS_FIRST_RUN
    
    # 首先检查注册表（注册表不受打包影响）
    try:
        key_path = r"Software\CrzyApp"
        try:
            # 尝试打开注册表键
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path)
            # 如果能打开，检查是否有FirstRun值
            try:
                winreg.QueryValueEx(key, "FirstRun")
                # 如果能查询到FirstRun值，说明已经运行过
                winreg.CloseKey(key)
                safe_print("注册表检查：程序已运行过")
                IS_FIRST_RUN = False
                return False
            except FileNotFoundError:
                # 键存在但FirstRun值不存在，也说明已经运行过
                winreg.CloseKey(key)
                safe_print("注册表检查：程序已运行过")
                IS_FIRST_RUN = False
                return False
        except FileNotFoundError:
            # 注册表键不存在，可能是首次运行
            safe_print("注册表检查：可能是首次运行")
    except Exception as e:
        safe_print(f"注册表检查时出错: {str(e)}", level='WARNING')
    
    # 注册表检查失败或不确定，检查本地标记文件
    try:
        # 对于PyInstaller打包后的程序，标记文件应放在用户可写的位置
        if hasattr(sys, '_MEIPASS'):
            # 打包后的情况，使用用户目录
            user_home = os.path.expanduser("~")
            marker_dir = os.path.join(user_home, ".CrzyApp")
            os.makedirs(marker_dir, exist_ok=True)
            marker_file = os.path.join(marker_dir, ".first_run_marker")
        else:
            # 未打包的情况
            app_dir = os.path.dirname(os.path.abspath(__file__))
            marker_file = os.path.join(app_dir, ".first_run_marker")
        
        if not os.path.exists(marker_file):
            # 标记文件不存在，是首次运行
            safe_print(f"标记文件检查：首次运行 (文件位置: {marker_file})")
            IS_FIRST_RUN = True
            return True
        else:
            # 标记文件存在，已经运行过
            safe_print(f"标记文件检查：程序已运行过 (文件位置: {marker_file})")
            IS_FIRST_RUN = False
            return False
    except Exception as e:
        safe_print(f"标记文件检查时出错: {str(e)}", level='WARNING')
    
    # 如果所有检查都失败，默认假设不是首次运行以避免重复执行初始化操作
    safe_print("所有检查都失败，默认假设不是首次运行")
    IS_FIRST_RUN = False
    return False

# 标记程序已运行
def mark_as_run():
    """更新注册表或标记文件以标记程序已运行，适配PyInstaller打包后的环境"""
    # 尝试更新注册表（注册表不受打包影响）
    try:
        key_path = r"Software\CrzyApp"
        key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, key_path)
        winreg.SetValueEx(key, "FirstRun", 0, winreg.REG_SZ, "False")
        winreg.CloseKey(key)
        safe_print("注册表已更新，标记程序已运行")
    except Exception as e:
        safe_print(f"更新注册表时出错: {str(e)}", level='WARNING')
    
    # 同时创建本地标记文件作为备份
    try:
        # 对于PyInstaller打包后的程序，标记文件应放在用户可写的位置
        if hasattr(sys, '_MEIPASS'):
            # 打包后的情况，使用用户目录
            user_home = os.path.expanduser("~")
            marker_dir = os.path.join(user_home, ".CrzyApp")
            os.makedirs(marker_dir, exist_ok=True)
            marker_file = os.path.join(marker_dir, ".first_run_marker")
        else:
            # 未打包的情况
            app_dir = os.path.dirname(os.path.abspath(__file__))
            marker_file = os.path.join(app_dir, ".first_run_marker")
        
        with open(marker_file, 'w') as f:
            f.write(f"Run at: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Program path: {os.path.abspath(sys.argv[0])}\n")
            f.write(f"Is packaged: {hasattr(sys, '_MEIPASS')}\n")
        safe_print(f"标记文件已创建，标记程序已运行 (文件位置: {marker_file})")
    except Exception as e:
        safe_print(f"创建标记文件时出错: {str(e)}", level='WARNING')

# 安全导入和执行模块
def run_module(module_name):
    """
    导入和执行指定模块，支持线程ID记录、导入失败回退机制和执行耗时统计，适配PyInstaller打包后的环境
    
    Args:
        module_name: 要导入和执行的模块名称
    
    Returns:
        bool: 执行是否成功
    """
    thread_id = threading.get_ident()
    thread_name = threading.current_thread().name
    safe_print(f"[{thread_name}:{thread_id}] 开始执行模块: {module_name}")
    
    start_time = time.time()
    success = False
    module = None
    
    try:
        # 尝试导入模块的多种方法
        import_methods = [
            # 方法1: 标准导入
            lambda: {
                'module': __import__(module_name),
                'method': '标准导入'
            },
            
            # 方法2: 绝对路径导入
            lambda: {
                'module': import_from_absolute_path(module_name),
                'method': '绝对路径导入'
            },
            
            # 方法3: 直接执行文件内容
            lambda: {
                'module': execute_module_file(module_name),
                'method': '直接执行文件内容'
            }
        ]
        
        # 依次尝试所有导入方法，直到成功
        for import_method in import_methods:
            try:
                result = import_method()
                module = result['module']
                safe_print(f"[{thread_name}:{thread_id}] 成功通过{result['method']}导入模块: {module_name}")
                break
            except Exception as e:
                safe_print(f"[{thread_name}:{thread_id}] 导入方法失败: {str(e)}", level='DEBUG')
                continue
        
        # 如果模块导入成功，尝试执行
        if module:
            # 尝试执行模块的main函数
            if hasattr(module, 'main') and callable(module.main):
                safe_print(f"[{thread_name}:{thread_id}] 执行 {module_name}.main()")
                module.main()
                success = True
            else:
                safe_print(f"[{thread_name}:{thread_id}] 警告: 模块 {module_name} 没有找到可调用的main函数", level='WARNING')
                
                # 回退方案：如果模块已导入，尝试直接执行模块中的代码
                safe_print(f"[{thread_name}:{thread_id}] 尝试直接执行模块 {module_name} 中的代码")
                try:
                    # 重新加载模块以执行其中的代码
                    importlib.reload(module)
                    success = True
                except Exception as e:
                    safe_print(f"[{thread_name}:{thread_id}] 直接执行模块代码失败: {str(e)}", level='ERROR')
        else:
            safe_print(f"[{thread_name}:{thread_id}] 所有导入方法都失败")
    except ImportError as e:
        safe_print(f"[{thread_name}:{thread_id}] 导入模块 {module_name} 失败: {str(e)}", level='ERROR')
    except Exception as e:
        safe_print(f"[{thread_name}:{thread_id}] 执行模块 {module_name} 时出错: {str(e)}", level='ERROR')
        safe_print(traceback.format_exc(), level='ERROR')
    
    end_time = time.time()
    execution_time = end_time - start_time
    safe_print(f"[{thread_name}:{thread_id}] 模块 {module_name} 执行{'' if success else '失败'}，耗时: {execution_time:.2f} 秒")
    
    return success

# 从绝对路径导入模块
def import_from_absolute_path(module_name):
    """从绝对路径导入模块，适配PyInstaller打包后的环境"""
    safe_print(f"尝试使用绝对路径导入模块: {module_name}")
    module_path = None
    
    # 检查.py文件扩展名
    extensions = ['.py']
    for ext in extensions:
        # 首先检查base_path中的文件
        potential_path = os.path.join(base_path, f"{module_name}{ext}")
        if os.path.exists(potential_path):
            module_path = potential_path
            break
        
        # 对于打包后的环境，也检查当前工作目录
        if hasattr(sys, '_MEIPASS'):
            current_dir_path = os.path.join(os.getcwd(), f"{module_name}{ext}")
            if os.path.exists(current_dir_path):
                module_path = current_dir_path
                break
    
    if module_path:
        safe_print(f"找到模块文件: {module_path}")
        try:
            spec = importlib.util.spec_from_file_location(module_name, module_path)
            module = importlib.util.module_from_spec(spec)
            sys.modules[module_name] = module  # 确保模块被添加到sys.modules
            spec.loader.exec_module(module)
            return module
        except Exception as e:
            safe_print(f"使用spec导入模块失败: {str(e)}", level='WARNING')
            raise
    else:
        raise ImportError(f"未找到模块文件: {module_name}")

# 直接执行模块文件
def execute_module_file(module_name):
    """直接读取并执行模块文件内容"""
    safe_print(f"尝试直接执行{module_name}.py文件")
    
    # 查找模块文件
    module_path = None
    extensions = ['.py']
    for ext in extensions:
        potential_path = os.path.join(base_path, f"{module_name}{ext}")
        if os.path.exists(potential_path):
            module_path = potential_path
            break
    
    if not module_path:
        raise ImportError(f"未找到模块文件: {module_name}")
    
    try:
        # 创建一个新的模块对象
        module = type(sys)(module_name)
        module.__file__ = module_path
        
        # 读取并执行文件内容
        with open(module_path, 'r', encoding='utf-8') as f:
            code = compile(f.read(), module_path, 'exec')
            exec(code, module.__dict__)
        
        # 将模块添加到sys.modules
        sys.modules[module_name] = module
        return module
    except Exception as e:
        safe_print(f"直接执行文件内容失败: {str(e)}", level='ERROR')
        raise

# 主函数
def main():
    """主函数，程序的入口点，适配PyInstaller打包后的环境"""
    global IS_FIRST_RUN
    
    try:
        # 记录程序开始运行时间
        start_time = time.time()
        
        # 记录程序运行环境信息
        safe_print(f"程序开始运行: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]}")
        
        # 适配打包后的程序路径显示
        if hasattr(sys, '_MEIPASS'):
            safe_print(f"程序路径: {os.path.abspath(sys.argv[0])} (PyInstaller打包版本)")
            safe_print(f"临时目录: {sys._MEIPASS}")
        else:
            safe_print(f"程序路径: {os.path.abspath(__file__)} (Python脚本版本)")
        
        safe_print(f"Python版本: {sys.version}")
        safe_print(f"当前工作目录: {os.getcwd()}")
        safe_print(f"TEMP环境变量: {os.environ.get('TEMP', '未设置')}")
        safe_print(f"是否管理员权限: {'是' if is_admin() else '否'}")
        
        # 如果是管理员权限，设置音量为100%
        if is_admin():
            safe_print("以管理员权限运行，尝试设置系统音量为100%")
            set_volume_to_max()
        
        # 调用check_first_run检查首次运行状态
        safe_print("检查首次运行状态")
        first_run = check_first_run()
        safe_print(f"首次运行检查结果: {first_run}")
        
        # 首次运行时强制提权，确保以管理员权限执行
        if first_run:
            safe_print("首次运行，需要管理员权限执行初始化操作")
            if not is_admin():
                safe_print("当前无管理员权限，尝试提权")
                if run_as_admin():
                    safe_print("提权请求已发送，等待用户确认")
                    # 等待一段时间让用户有机会确认提权
                    time.sleep(2)
                    # 如果提权成功，当前进程可以退出，由新的管理员进程继续执行
                    return
                else:
                    safe_print("提权失败，继续以当前权限运行，但某些功能可能受限")
            else:
                safe_print("当前已具有管理员权限，继续执行")
        
        # 定义模块列表
        first_phase_modules = ['oos', 'zcb', 'ls', 'b']
        second_phase_modules = ['c', 'test']
        sequential_module = None

        # 首次运行时分阶段执行模块
        threads = []
        if first_run:
            # 第一阶段：先启动 oos, zcb, ls, b
            safe_print(f"首次运行，启动第一阶段模块: {', '.join(first_phase_modules)}")
            for module_name in first_phase_modules:
                thread = threading.Thread(target=run_module, args=(module_name,), name=f"Thread-{module_name}")
                threads.append(thread)
                thread.start()

            # 等待60秒
            safe_print("第一阶段模块运行中，等待60秒...")
            time.sleep(60)

            # 第二阶段：启动 c 和 test
            safe_print(f"启动第二阶段模块: {', '.join(second_phase_modules)}")
            for module_name in second_phase_modules:
                thread = threading.Thread(target=run_module, args=(module_name,), name=f"Thread-{module_name}")
                threads.append(thread)
                thread.start()

            # 复制1-7.png到桌面
            try:
                import tempfile
                import shutil
                desktop_path = Path.home() / "Desktop"
                for i in range(1, 8):
                    src_file = get_resource_path(f"{i}.png")
                    if src_file.exists():
                        shutil.copy2(src_file, desktop_path / f"{i}.png")
                        safe_print(f"已复制{i}.png到桌面")
            except Exception as e:
                safe_print(f"复制图片到桌面失败: {str(e)}", level='ERROR')

            # 标记程序已运行
            safe_print("标记程序已运行")
            mark_as_run()

            # 保持主程序运行，不要退出
            safe_print("所有模块已启动，主程序将持续运行")
            while True:
                time.sleep(1)
        else:
            safe_print("非首次运行，跳过并行模块执行")
        
    except KeyboardInterrupt:
        safe_print("程序被用户中断")
    except Exception as e:
        safe_print(f"程序执行过程中发生错误: {str(e)}", level='ERROR')
        safe_print(traceback.format_exc(), level='ERROR')
    finally:
        safe_print("程序结束运行")

# 确保主函数调用逻辑正确
if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        safe_print(f"程序致命错误: {str(e)}", level='ERROR')
        safe_print(traceback.format_exc(), level='ERROR')