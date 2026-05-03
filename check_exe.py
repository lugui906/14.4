import zipfile
z = zipfile.ZipFile('dist/main.exe', 'r')
files = [n for n in z.namelist() if 'png' in n or 'mp3' in n or 'ico' in n]
print(files[:20])
z.close()
