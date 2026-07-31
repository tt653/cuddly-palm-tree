"""下载 UCI Online Retail II 数据集"""
import os
import urllib.request
import zipfile

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
os.makedirs(DATA_DIR, exist_ok=True)

# UCI 下载链接（Online Retail II）
URL = "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"
ZIP_PATH = os.path.join(DATA_DIR, "online_retail_ii.zip")

print(f"Downloading from {URL} ...")
urllib.request.urlretrieve(URL, ZIP_PATH)
print(f"Downloaded to {ZIP_PATH} ({os.path.getsize(ZIP_PATH)/1024/1024:.1f} MB)")

# 解压
print("Extracting...")
with zipfile.ZipFile(ZIP_PATH, "r") as z:
    z.extractall(DATA_DIR)
    print("Files extracted:", z.namelist())

# 列出最终文件
print("\nFinal files in data/:")
for f in os.listdir(DATA_DIR):
    full = os.path.join(DATA_DIR, f)
    if os.path.isfile(full):
        print(f"  {f} ({os.path.getsize(full)/1024/1024:.2f} MB)")
