import ctypes
import os
import time

def test_mci_wav():
    """测试 MCI 播放 WAV 文件"""
    winmm = ctypes.windll.winmm

    # 创建一个简单的 WAV 文件进行测试
    import struct
    import math

    sample_rate = 44100
    duration = 3  # 秒
    frequency = 440  # Hz (A4)

    num_samples = int(sample_rate * duration)
    samples = []
    for i in range(num_samples):
        t = i / sample_rate
        sample = int(32767 * math.sin(2 * math.pi * frequency * t))
        samples.append(struct.pack('<h', sample))

    wav_path = "test_tone.wav"
    with open(wav_path, 'wb') as f:
        # WAV header
        f.write(b'RIFF')
        f.write(struct.pack('<I', 36 + len(b''.join(samples))))
        f.write(b'WAVE')
        f.write(b'fmt ')
        f.write(struct.pack('<I', 16))  # Subchunk1Size
        f.write(struct.pack('<H', 1))   # AudioFormat (PCM)
        f.write(struct.pack('<H', 1))   # NumChannels
        f.write(struct.pack('<I', sample_rate))  # SampleRate
        f.write(struct.pack('<I', sample_rate * 2))  # ByteRate
        f.write(struct.pack('<H', 2))   # BlockAlign
        f.write(struct.pack('<H', 16))  # BitsPerSample
        f.write(b'data')
        f.write(struct.pack('<I', len(b''.join(samples))))
        f.write(b''.join(samples))

    print(f"WAV 测试文件已创建: {wav_path}")

    def get_error(result):
        error_buffer = ctypes.create_unicode_buffer(128)
        winmm.mciGetErrorStringW(result, error_buffer, 128)
        return error_buffer.value

    # 使用 waveaudio 类型打开
    alias = "TestWAV"
    cmd = f'open "{os.path.abspath(wav_path)}" type waveaudio alias {alias}'
    result = winmm.mciSendStringW(cmd, None, 0, None)
    print(f"open result: {result}")
    if result != 0:
        print(f"错误: {get_error(result)}")
        return

    # 播放
    result = winmm.mciSendStringW(f'play {alias}', None, 0, None)
    if result != 0:
        print(f"play 错误: {get_error(result)}")
        winmm.mciSendStringW(f'close {alias}', None, 0, None)
        return

    print("正在播放 3 秒测试音...")
    time.sleep(3)

    winmm.mciSendStringW(f'stop {alias}', None, 0, None)
    winmm.mciSendStringW(f'close {alias}', None, 0, None)
    print("完成！")

    # 清理
    os.remove(wav_path)

if __name__ == "__main__":
    test_mci_wav()