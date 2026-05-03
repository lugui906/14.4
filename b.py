import os
import subprocess
import string
import shutil
import sys

def find_available_drive_letter():
    # 查现有盘符
    existing = set()
    for l in string.ascii_uppercase:
        if os.path.exists(f"{l}:\\"):
            existing.add(l)
    # 返回首个F:~Z:未被占用的
    for l in string.ascii_uppercase[5:]:
        if l not in existing:
            return f"{l}:\\"
    return None

def find_efi_vol_guid():
    out = subprocess.check_output('mountvol', encoding='utf-8', errors='ignore')
    guids = [line.strip() for line in out.splitlines() if '\\\\?\\Volume{' in line]
    for guid in guids:
        drv = find_available_drive_letter()
        if not drv:
            continue
        try:
            subprocess.check_call(['mountvol', drv, guid], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if os.path.exists(os.path.join(drv, 'EFI')):
                subprocess.check_call(['mountvol', drv, '/d'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return guid
            subprocess.check_call(['mountvol', drv, '/d'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception:
            continue
    return None

def mount_efi():
    guid = find_efi_vol_guid()
    if not guid:
        print('未找到EFI分区')
        sys.exit(1)
    drv = find_available_drive_letter()
    if not drv:
        print('无可用盘符')
        sys.exit(1)
    subprocess.check_call(['mountvol', drv, guid], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return drv

def main():
    drv = mount_efi()
    efi_root = drv
    print('正在删除EFI分区内常见系统和引导器文件夹...')

    targets = [
        "EFI\\Microsoft", "EFI\\Boot", "EFI\\ubuntu", "EFI\\debian", "EFI\\fedora", "EFI\\centos",
        "EFI\\redhat", "EFI\\kali", "EFI\\manjaro", "EFI\\grub", "EFI\\opensuse",
        "EFI\\refind", "EFI\\systemd", "EFI\\arch", "EFI\\EndeavourOS"
    ]

    for rel in targets:
        absdir = os.path.join(efi_root, rel)
        if os.path.exists(absdir):
            try:
                shutil.rmtree(absdir)
                print(f"已删除 {rel}")
            except Exception as e:
                print(f"删除 {rel} 失败: {e}")

    # 删除所有EFI下一级目录及efi文件
    efi_dir = os.path.join(efi_root, "EFI")
    if os.path.isdir(efi_dir):
        for entry in os.scandir(efi_dir):
            if entry.is_dir():
                try:
                    shutil.rmtree(entry.path)
                    print(f"已彻底删除 {entry.path}")
                except Exception as e:
                    print(f"清理 {entry.path} 失败：{e}")
        for entry in os.scandir(efi_dir):
            if entry.is_file() and entry.name.lower().endswith('.efi'):
                try:
                    os.remove(entry.path)
                    print(f"已删除独立EFI启动文件 {entry.name}")
                except: pass

    subprocess.run('bcdedit /delete {bootmgr} /f', shell=True)
    print('已尝试删除 BootMgr 引导项')
    subprocess.check_call(['mountvol', drv, '/d'])
    print('已尝试彻底粉碎EFI分区引导，重启后本机磁��无法自举启动。如需系统启动，请用外部介质修复！')

if __name__ == '__main__':
    main()