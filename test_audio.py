import ctypes
import time

def test_mci_playback():
    """测试 MCI API 播放音频"""
    winmm = ctypes.windll.winmm
    mciSendString = winmm.mciSendStringW
    mciSendString.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p, ctypes.c_uint, ctypes.c_void_p]
    mciSendString.restype = ctypes.c_uint
    
    mp3_path = "321.mp3"
    
    # 方法1：尝试使用 MPEGVideo 类型
    print("尝试方法1: MPEGVideo类型")
    alias = "TestMP31"
    cmd = f'open "{mp3_path}" type MPEGVideo alias {alias}'
    result = mciSendString(cmd, None, 0, None)
    if result == 0:
        print("✓ MPEGVideo类型打开成功")
        mciSendString(f'play {alias}', None, 0, None)
        print("正在播放...按回车停止")
        input()
        mciSendString(f'close {alias}', None, 0, None)
        return True
    else:
        print(f"✗ MPEGVideo类型失败，错误码: {result}")
    
    # 方法2：尝试使用 MPGVideo 类型（简化版）
    print("\n尝试方法2: MPGVideo类型")
    alias = "TestMP32"
    cmd = f'open "{mp3_path}" type MPGVideo alias {alias}'
    result = mciSendString(cmd, None, 0, None)
    if result == 0:
        print("✓ MPGVideo类型打开成功")
        mciSendString(f'play {alias}', None, 0, None)
        print("正在播放...按回车停止")
        input()
        mciSendString(f'close {alias}', None, 0, None)
        return True
    else:
        print(f"✗ MPGVideo类型失败，错误码: {result}")
    
    # 方法3：不指定类型（让MCI自动检测）
    print("\n尝试方法3: 不指定类型")
    alias = "TestMP33"
    cmd = f'open "{mp3_path}" alias {alias}'
    result = mciSendString(cmd, None, 0, None)
    if result == 0:
        print("✓ 自动检测类型打开成功")
        mciSendString(f'play {alias}', None, 0, None)
        print("正在播放...按回车停止")
        input()
        mciSendString(f'close {alias}', None, 0, None)
        return True
    else:
        print(f"✗ 自动检测类型失败，错误码: {result}")
    
    print("\n所有方法都失败了！")
    return False

if __name__ == "__main__":
    test_mci_playback()