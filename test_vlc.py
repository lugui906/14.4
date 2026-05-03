import os
import sys
import time

def test_vlc():
    """测试 VLC 音频播放 - 播放239秒"""
    try:
        # 设置 VLC DLL 路径
        vlc_path = r"C:\Program Files\VideoLAN\VLC"
        if os.path.exists(vlc_path):
            os.add_dll_directory(vlc_path)
            print(f"已添加 VLC 路径: {vlc_path}")
        else:
            print(f"VLC 未安装在默认位置: {vlc_path}")

        import vlc

        mp3_path = "321.mp3"

        if not os.path.exists(mp3_path):
            print(f"错误: {mp3_path} 不存在")
            return False

        print(f"找到音频文件: {os.path.abspath(mp3_path)}")
        print("正在尝试播放...")

        # 创建 VLC 实例
        instance = vlc.Instance('--no-video')
        player = instance.media_player_new()
        media = instance.media_new(os.path.abspath(mp3_path))
        player.set_media(media)
        player.play()

        print(f"正在播放...（239秒后停止）")
        time.sleep(239)

        player.stop()
        player.release()
        instance.release()

        print("播放测试完成！")
        return True
    except Exception as e:
        print(f"VLC 测试失败: {e}")
        return False

if __name__ == "__main__":
    test_vlc()