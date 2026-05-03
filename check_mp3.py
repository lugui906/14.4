import os

mp3_path = "321.mp3"
print(f"文件大小: {os.path.getsize(mp3_path)} bytes")

with open(mp3_path, 'rb') as f:
    header = f.read(16)
    print(f"文件头 (hex): {header.hex()}")
    print(f"文件头 (bytes): {list(header)}")

if header[0] == 0xFF and (header[1] & 0xE0) == 0xE0:
    print("✓ 文件是有效的 MP3 帧头")
elif header[:3] == b'ID3':
    print("✓ 文件是 ID3 标签的 MP3")
else:
    print("✗ 警告: 文件头不像是标准的 MP3 文件")