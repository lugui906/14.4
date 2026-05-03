import ctypes
import os
import time

def test_mci_with_type():
    """测试 MCI 播放音频 - 指定设备类型"""
    winmm = ctypes.windll.winmm

    mp3_path = os.path.abspath("321.mp3")
    print(f"MP3 路径: {mp3_path}")
    print(f"文件存在: {os.path.exists(mp3_path)}")

    def get_error(result):
        error_buffer = ctypes.create_unicode_buffer(128)
        winmm.mciGetErrorStringW(result, error_buffer, 128)
        return error_buffer.value

    # 尝试不同的设备类型
    types = ["MPEGVideo", "mpegvideo", "waveaudio", "sequencer", ""]

    for device_type in types:
        alias = "TestMP3"
        if device_type:
            cmd = f'open "{mp3_path}" type {device_type} alias {alias}'
        else:
            cmd = f'open "{mp3_path}" alias {alias}'

        print(f"\n尝试类型: '{device_type}'")
        result = winmm.mciSendStringW(cmd, None, 0, None)
        print(f"  open result: {result}")

        if result != 0:
            print(f"  错误: {get_error(result)}")
            continue

        # 播放
        result = winmm.mciSendStringW(f'play {alias}', None, 0, None)
        if result != 0:
            print(f"  play 错误: {get_error(result)}")
            winmm.mciSendStringW(f'close {alias}', None, 0, None)
            continue

        print(f"  播放成功！正在播放...（5秒后停止）")
        time.sleep(5)

        winmm.mciSendStringW(f'stop {alias}', None, 0, None)
        winmm.mciSendStringW(f'close {alias}', None, 0, None)
        print("  完成！")
        return True

    print("\n所有类型都失败了！")
    return False

if __name__ == "__main__":
    test_mci_with_type()