import win32com.client

def test_wmp_playback():
    """测试使用 Windows Media Player COM 对象播放音频"""
    try:
        wmp = win32com.client.Dispatch("WMPlayer.OCX.7")
        wmp.URL = "321.mp3"
        wmp.settings.volume = 100
        wmp.controls.play()
        
        print("正在播放...按回车停止")
        input()
        
        wmp.controls.stop()
        return True
    except Exception as e:
        print(f"Windows Media Player 播放失败: {e}")
        return False

if __name__ == "__main__":
    test_wmp_playback()