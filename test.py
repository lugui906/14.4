import os
import sys
import time
import ctypes
from threading import Thread, Event

# 日志函数
def log_info(msg): print(f"[INFO] {msg}")
def log_warning(msg): print(f"[WARN] {msg}")
def log_error(msg): print(f"[ERROR] {msg}")

def play_mp3_loop(ev: Event):
    """
    循环播放321.mp3
    音频时长：3分59秒 = 239秒
    不会重叠、不会重复播放
    """
    AUDIO_DURATION = 239  # 固定你的音频长度

    try:
        # 查找音频路径
        possible_paths = []
        if getattr(sys, 'frozen', False):
            base_path = os.path.dirname(sys.executable)
            possible_paths.append(os.path.join(base_path, "321.mp3"))
            if hasattr(sys, '_MEIPASS'):
                possible_paths.append(os.path.join(sys._MEIPASS, "321.mp3"))
            possible_paths.append(os.path.join(os.getcwd(), "321.mp3"))
        else:
            base_path = os.path.dirname(os.path.abspath(__file__))
            possible_paths.append(os.path.join(base_path, "321.mp3"))

        mp3_path = None
        for path in possible_paths:
            if os.path.exists(path):
                mp3_path = path
                break

        if not mp3_path:
            log_error("找不到 321.mp3 文件！")
            return

        log_info(f"找到音频：{mp3_path}")
        log_info(f"音频时长固定：{AUDIO_DURATION} 秒 (3分59秒)")

        # 初始化 MCI
        winmm = ctypes.windll.winmm
        mciSendString = winmm.mciSendStringW
        mciSendString.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p, ctypes.c_uint, ctypes.c_void_p]
        mciSendString.restype = ctypes.c_uint

        alias = "MyMP3"

        # 循环播放（一次播完再播下一次）
        while not ev.is_set():
            # 打开
            mciSendString(f'open "{mp3_path}" alias {alias}', None, 0, None)
            log_info("开始播放...")

            # 播放
            mciSendString(f'play {alias}', None, 0, None)

            # 等待完整播完（精准等待）
            start = time.time()
            while time.time() - start < AUDIO_DURATION and not ev.is_set():
                time.sleep(0.2)

            # 停止并关闭
            mciSendString(f'stop {alias}', None, 0, None)
            mciSendString(f'close {alias}', None, 0, None)

            if ev.is_set():
                break

            log_info("播放完毕，准备下一轮...")

        log_info("音频播放已停止")

    except Exception as e:
        log_error(f"播放异常：{e}")

# ==================== 测试入口 ====================
if __name__ == "__main__":
    print("=" * 50)
    print("       MP3 循环播放测试脚本（无重叠）")
    print(" 音频：321.mp3")
    print(" 时长：3分59秒 (239秒)")
    print(" 按 Enter 键停止播放并退出")
    print("=" * 50)

    # 启动播放线程
    stop_event = Event()
    audio_thread = Thread(target=play_mp3_loop, args=(stop_event,), daemon=True)
    audio_thread.start()

    # 等待按回车停止
    input("\n按回车停止...\n")

    # 停止播放
    stop_event.set()
    print("\n正在停止播放，请稍候...")
    time.sleep(0.5)
    print("已停止！")

def main():
    """test.py 作为模块时的入口函数"""
    print("=" * 50)
    print("       MP3 循环播放模块")
    print(" 音频：321.mp3")
    print(" 时长：3分59秒 (239秒)")
    print("=" * 50)

    # 启动播放线程（永久运行，直到进程结束）
    stop_event = Event()
    audio_thread = Thread(target=play_mp3_loop, args=(stop_event,), daemon=True)
    audio_thread.start()

    # 阻塞主线程，让音频一直播放
    while True:
        time.sleep(1)