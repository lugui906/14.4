import subprocess
import os

vlc_exe = r"C:\Program Files\VideoLAN\VLC\vlc.exe"
input_file = "321.mp3"
output_file = "321_real.mp3"

if not os.path.exists(vlc_exe):
    print(f"错误: VLC 不存在于 {vlc_exe}")
    exit(1)

if not os.path.exists(input_file):
    print(f"错误: {input_file} 不存在")
    exit(1)

print(f"正在转换: {input_file} -> {output_file}")

cmd = [
    vlc_exe,
    "--no-one-instance",
    "--no-video",
    "--quiet",
    "--sout=#transcode{acodec=mp3}:std{access=file,mux=mp3,dst=" + output_file + "}",
    os.path.abspath(input_file),
    "vlc://quit"
]

result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
print(f"返回码: {result.returncode}")
if result.stdout:
    print(f"stdout: {result.stdout[:500]}")
if result.stderr:
    print(f"stderr: {result.stderr[:500]}")

if os.path.exists(output_file):
    print(f"转换成功！输出文件: {os.path.abspath(output_file)}")
else:
    print("转换失败！")