import os
import time
import subprocess

def test_wmp():
    """测试 Windows Media Player COM 播放"""
    try:
        import win32com.client

        wmp = win32com.client.Dispatch("WMPlayer.OCX.7")
        wmp.URL = os.path.abspath("321.mp3")
        wmp.settings.volume = 100

        # 检查媒体信息
        media = wmp.mediaCollection.add(wmp.URL)
        print(f"媒体名称: {media.name}")
        print(f"媒体时长: {media.duration} 秒")

        wmp.controls.play()
        print("正在播放...（10秒后停止）")
        time.sleep(10)
        wmp.controls.stop()
        print("完成！")
        return True
    except Exception as e:
        print(f"WMP 测试失败: {e}")
        return False

if __name__ == "__main__":
    test_wmp()