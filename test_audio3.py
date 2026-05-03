import ctypes
import time
import os

def test_mci_playback_full_path():
    """测试使用完整路径的 MCI 音频播放"""
    winmm = ctypes.windll.winmm
    mciSendString = winmm.mciSendStringW
    mciSendString.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p, ctypes.c_uint, ctypes.c_void_p]
    mciSendString.restype = ctypes.c_uint
    
    # 获取完整路径
    mp3_path = os.path.abspath("321.mp3")
    print(f"MP3 文件路径: {mp3_path}")
    print(f"文件存在: {os.path.exists(mp3_path)}")
    
    # 初始化 MCI
    result = mciSendString("open waveaudio", None, 0, None)
    print(f"初始化 waveaudio: {result}")
    
    # 尝试使用 waveaudio 类型
    alias = "TestMP3"
    cmd = f'open "{mp3_path}" type waveaudio alias {alias}'
    result = mciSendString(cmd, None, 0, None)
    if result == 0:
        print("✓ waveaudio类型打开成功")
        mciSendString(f'play {alias}', None, 0, None)
        print("正在播放...按回车停止")
        input()
        mciSendString(f'close {alias}', None, 0, None)
        return True
    else:
        print(f"✗ waveaudio类型失败，错误码: {result}")
    
    # 尝试使用 sequencer 类型
    cmd = f'open "{mp3_path}" type sequencer alias {alias}'
    result = mciSendString(cmd, None, 0, None)
    if result == 0:
        print("✓ sequencer类型打开成功")
        mciSendString(f'play {alias}', None, 0, None)
        print("正在播放...按回车停止")
        input()
        mciSendString(f'close {alias}', None, 0, None)
        return True
    else:
        print(f"✗ sequencer类型失败，错误码: {result}")
    
    print("\n所有方法都失败了！")
    return False

if __name__ == "__main__":
    test_mci_playback_full_path()