# -*- coding: utf-8 -*-
"""
Created on Wed Nov 12 10:01:09 2025

@author: jerry
"""

# ===== 套件 =====
import os, sys, subprocess, msvcrt, ctypes
import time, datetime
import re, configparser
import shutil
from tkinter import filedialog
import mss, psutil

# ===== 版本 =====
print("螢幕錄影 [版本 Alpha 1.0.2]\n")

# ===== 設定 =====
fps = 32
segment_minutes = 15
segment_seconds = int(segment_minutes * 60)
min_free_gb = 1

config_file         = 'screen_recording_config.ini'
default_ffmpeg_path = r"C:\ffmpeg\bin\ffmpeg.exe"
default_output_dir  = r"C:\Users\Public\Videos"

config = configparser.ConfigParser()

# ===== 防休眠 =====
def prevent_sleep():
    ES_CONTINUOUS       = 0x80000000
    ES_SYSTEM_REQUIRED  = 0x00000001
    ES_DISPLAY_REQUIRED = 0x00000002
    
    try:
        ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED | ES_DISPLAY_REQUIRED)
        print("💡 已啟用防休眠模式")
    
    except Exception:
        pass

def allow_sleep():
    ES_CONTINUOUS = 0x80000000
    
    try:
        ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS)
        print("🌙 已恢復系統休眠設定")
    
    except Exception:
        pass

# ===== 設定檔 =====
def load_config():
    if os.path.exists(config_file):
        config.read(config_file, encoding = 'utf-8')
    
    else:
        config['ffmpeg'] = {'ffmpeg_path': default_ffmpeg_path}
        config['output'] = {'output_path': default_output_dir}
        
        with open(config_file, 'w', encoding='utf-8') as f:
            config.write(f)
        
        print(f"已建立預設配置文件: {config_file}")

def save_config(ffmpeg_path, output_path):
    config['ffmpeg']['ffmpeg_path'] = os.path.normpath(ffmpeg_path)
    config['output']['output_path'] = os.path.normpath(output_path)
    os.makedirs(output_path, exist_ok=True)
    
    with open(config_file, 'w', encoding='utf-8') as f:
        config.write(f)
    
    print(f"{config_file} 修改完成！\n")

def check_paths():
    ffmpeg_path = config.get('ffmpeg', 'ffmpeg_path', fallback = default_ffmpeg_path)
    output_path = config.get('output', 'output_path', fallback = default_output_dir)
    save_path = False

    if not os.path.isfile(ffmpeg_path):
        # 驗證是否為 ffmpeg.exe
        while True:
            ffmpeg_path = filedialog.askopenfilename(title = "選擇 ffmpeg 執行檔")
            
            if os.path.basename(ffmpeg_path) == "ffmpeg.exe":
                break
            
            else:
                print("選擇錯誤，請重新選擇 ffmpeg.exe ！")
        
        save_path = True
    
    if not os.path.isdir(output_path):
        output_path = filedialog.askdirectory(title = "選擇輸出資料夾")
        save_path = True
    
    if save_path:
        save_config(ffmpeg_path, output_path)
    
    return ffmpeg_path, output_path

def ini_main():
    try:
        load_config()
        return check_paths()
    
    except Exception as e:
        print(f"處理配置文件時發生錯誤: {e}")

# ===== 音訊裝置 =====
def list_audio_devices(ffmpeg_path):
    cmd = [ffmpeg_path, "-list_devices", "true", "-f", "dshow", "-i", "dummy"]
    
    try:
        result = subprocess.run(
                                cmd,
                                stdout   = subprocess.PIPE,
                                stderr   = subprocess.PIPE,
                                stdin    = subprocess.DEVNULL,
                                text     = True,
                                encoding = "utf-8",
                                errors   = "ignore"
                                )
        
        output = result.stderr
        devices = re.findall(r'\[dshow @ .*?\]\s+"([^"]+)"\s+\(audio\)', output)
        return devices
    
    except FileNotFoundError:
        print(f"⚠️ ffmpeg 路徑不存在: {ffmpeg_path}")
        return []
    
    except subprocess.CalledProcessError as e:
        print(f"⚠️ ffmpeg 執行失敗: {e}")
        return []

def choose_device(devices):
    print("🎧 可用音訊裝置：")
    
    for idx, d in enumerate(devices):
        print(f"{idx + 1}. {d}")
    
    print()
    
    while True:
        choice = input("請輸入想使用的裝置編號：")
        
        if choice.isdigit() and 1 <= int(choice) <= len(devices):
            return devices[int(choice) - 1]
        
        else:
            print("輸入錯誤，請重新輸入")

# ===== 檢查硬碟空間 =====
def check_disk_space(path, min_gb = min_free_gb):
    total, used, free = shutil.disk_usage(path)
    free_gb = free / (1024 ** 3)
    
    return free_gb >= min_gb, free_gb

# ===== 檢查 GPU 功能 =====
def get_gpu_usage():
    try:
        result = subprocess.run(
                                [
                                 "nvidia-smi",
                                 "--query-gpu=utilization.gpu",
                                 "--format=csv,noheader,nounits"
                                 ],
                                capture_output = True,
                                text = True
                                )
        
        return int(result.stdout.strip())
    
    except:
        return None

# ===== 合併分段（只合併本次 session 的檔案） =====
def merge_segments_for_session(output_dir, ffmpeg_path, session_prefix):
    # 找出與 session_prefix 開頭且符合 part 的檔案（排序）
    candidates = []
    
    for fname in os.listdir(output_dir):
        if fname.startswith(session_prefix) and fname.endswith(".mkv") and "_merged" not in fname:
            candidates.append(fname)
            
    candidates.sort()  # 依檔名排序（part1, part2, ...）

    if len(candidates) <= 1:
        print("📹 只有一個或沒有檔案，無需合併。")
        return None

    merge_list_path = os.path.join(output_dir, f"{session_prefix}_merge_list.txt")
    
    with open(merge_list_path, "w", encoding = "utf-8") as f:
        for fname in candidates:
            abs_path = os.path.join(output_dir, fname)
            f.write(f"file '{abs_path}'\n")

    # merged 檔名以 session_prefix 為主 (只帶錄影開始時間)，如： screen_recording_YYYYmmdd-HHMMSS_merged.mkv
    merged_filename = f"{session_prefix}_merged.mkv"
    merged_path = os.path.join(output_dir, merged_filename)

    # 使用 -c:v copy 保留影片流，對音訊重新封裝成 aac（可以修正時間戳/音軸問題）
    cmd = [
           ffmpeg_path, "-f", "concat", "-safe", "0", "-i", merge_list_path,
           "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
           merged_path
           ]

    print("\n🛠️ 正在合併影片（會重新封裝音訊以修正時間戳）…")
    
    try:
        subprocess.run(cmd, check=True)
        print(f"\n✅ 已完成合併：{merged_path}")
        # 回傳合併檔案路徑、合併用的候選檔、merge_list_path（後續可用來刪除）
        return merged_path, candidates, merge_list_path
    
    except subprocess.CalledProcessError as e:
        print(f"❌ 合併發生錯誤：{e}")
        return None

# ===== 錄影迴圈 =====
def start_recording():
    prevent_sleep()  # 啟用防休眠

    # 建立本次 session 前綴（用錄影開始時間），所有分段以此為開頭
    session_prefix = datetime.datetime.now().strftime("screen_recording_%Y%m%d-%H%M%S")
    start_time     = time.time()
    frame_count    = 0
    segment_count  = 1
    recorded_files = []
    
    # 分段標籤補 0
    segment_tag = ""
    for s in range(3 - len(str(segment_count))):
        segment_tag += "0"
    segment_tag += str(segment_count)
    
    # 第一個分段檔名
    output_file = os.path.join(output_dir, f"{session_prefix}_part{segment_tag}.mkv")
    recorded_files.append(output_file)

    cmd = [
           ffmpeg_path, "-y",
           "-hide_banner", "-loglevel", "error",
           "-f", "gdigrab",
           "-framerate", str(fps),
           "-offset_x", str(monitor['left']),
           "-offset_y", str(monitor['top']),
           "-video_size", f"{width}x{height}",
           "-i", "desktop",
           "-f", "dshow",
           "-i", f"audio={selected_audio}",
           "-c:v", video_codec,
           "-preset", preset,
           "-c:a", "aac",
           "-b:a", "192k",
           "-pix_fmt", "yuv420p",
           output_file
           ]

    try:
        process = subprocess.Popen(
                                   cmd, 
                                   stdin  = subprocess.PIPE, 
                                   stdout = subprocess.DEVNULL, 
                                   stderr = subprocess.PIPE
                                   )
    
    except Exception as e:
        print(f"⚠️ 錄影啟動失敗: {e}")
        allow_sleep()
        return

    print("\n🎥 開始錄影 + 🎤 錄音中...\n")
    print("▶ 按 Enter 停止錄影\n")

    try:
        while True:
            time.sleep(1)
            cpu_usage  = psutil.cpu_percent()
            gpu_usage  = get_gpu_usage()
            elapsed    = time.time() - start_time
            hours, rem = divmod(int(elapsed), 3600)
            minutes, seconds = divmod(rem, 60)
            duration = f"{hours:02d}:{minutes:02d}:{seconds:02d}"

            frame_count += fps
            current_fps = frame_count / elapsed if elapsed > 0 else 0
            enough_space, free_gb = check_disk_space(output_dir)

            if not enough_space:
                print(f"\n⚠️ 磁碟空間不足 ({free_gb:.2f} GB)，自動停止錄影！")
                break

            gpu_str = f"{gpu_usage}%" if gpu_usage is not None else "N/A"
            line = f"⏱  {duration}  |  🎞  FPS: {current_fps:.1f}  |  CPU: {cpu_usage:.0f}%  |  GPU: {gpu_str}  | Free Disk: {free_gb:.1f} GB"
            sys.stdout.write(f"\r{line.ljust(81)}")
            sys.stdout.flush()

            # 偵測 Enter 停止
            if msvcrt.kbhit() and msvcrt.getwch() == '\r':
                break

            # 分段檢查
            if elapsed >= segment_seconds * segment_count:
                # 優雅停止當前 ffmpeg 使其完成封裝
                try:
                    process.communicate(input = b'q', timeout = 5)
                
                except:
                    process.kill()

                segment_count += 1
                
                segment_tag = ""
                for s in range(3 - len(str(segment_count))):
                    segment_tag += "0"
                segment_tag += str(segment_count)
                
                output_file = os.path.join(output_dir, f"{session_prefix}_part{segment_tag}.mkv")
                recorded_files.append(output_file)
                cmd[-1] = output_file
                process = subprocess.Popen(
                                           cmd,
                                           stdin  = subprocess.PIPE,
                                           stdout = subprocess.DEVNULL,
                                           stderr = subprocess.PIPE
                                           )
                
                print(f"\n\n▶ 分段錄影：part{segment_tag} 開始")

    except KeyboardInterrupt:
        pass

    # 停止錄影
    try:
        process.communicate(input = b'q', timeout = 5)
        
    except:
        process.kill()

    elapsed = time.time() - start_time
    hours, rem = divmod(int(elapsed), 3600)
    minutes, seconds = divmod(rem, 60)
    
    print(f"\n\n✅ 錄影已停止，共錄製 {hours:02d}:{minutes:02d}:{seconds:02d}，平均 FPS 約 {frame_count/elapsed:.1f}")
    print(f"📁 檔案保存至: {output_dir}")
    
    allow_sleep()  # 重啟休眠
    
    # ===== 錄影結束後檢查有幾個分段 =====
    candidates = []
    for fname in os.listdir(output_dir):
        if fname.startswith(session_prefix) and fname.endswith(".mkv"):
            candidates.append(fname)
    
    candidates.sort()
    
    # ===== 如果只有一個分段，就不詢問合併與刪除 =====
    if len(candidates) <= 1:
        print("\n📹 本次錄影僅產生一個分段，無需合併或刪除。")

        return
    
    # ===== 錄影結束後詢問是否合併（只會合併本次 session 檔案） =====
    print("\n" + "=" * 35)
    ans = input("\n是否要合併本次錄影的所有分段？(Y/N)：").strip().lower()
    merged_info = None
    
    if ans == 'y':
        prevent_sleep()
        
        result = merge_segments_for_session(output_dir, ffmpeg_path, session_prefix)
        
        if result:
            merged_path, candidates, merge_list_path = result
            merged_info = (merged_path, candidates, merge_list_path)
            print(f"📦 合併檔案：{merged_path}")
        
        allow_sleep()
        
        # ===== 如果合併完成或不合併，詢問是否刪除分段檔案 =====
        print("\n" + "=" * 35)
        ans2 = input("\n是否要刪除本次錄影的分段檔案？(Y/N)：").strip().lower()
        
        if ans2 == 'y':
            # 優先使用合併清單（最準確）
            merge_list_path = os.path.join(output_dir, f"{session_prefix}_merge_list.txt")
            deleted_files = []
        
            if os.path.exists(merge_list_path):
                with open(merge_list_path, "r", encoding = "utf-8") as f:
                    for line in f:
                        m = re.search(r"file '(.+?)'", line)
                        
                        if m:
                            target = m.group(1)
                            
                            if os.path.exists(target):
                                try:
                                    os.remove(target)
                                    deleted_files.append(os.path.basename(target))
                                
                                except Exception as e:
                                    print(f"刪除失敗：{target} ({e})")
        
                print("\n🧹 已刪除以下分段檔案：")
                
                for f in deleted_files:
                    print(f"  - {f}")
        
                try:
                    os.remove(merge_list_path)
                    print(f"\n🗑️ 已刪除合併清單：{os.path.basename(merge_list_path)}")
                
                except Exception as e:
                    print(f"刪除合併清單失敗：{e}")
            
            else:
                print("⚠️ 找不到合併清單，未刪除任何檔案。")


# ===== 路徑初始化 =====
ffmpeg_path, output_dir = ini_main()
os.makedirs(output_dir, exist_ok=True)
print(f"ffmpeg 路徑 = {ffmpeg_path}")
print(f"輸出路徑    = {output_dir}")
print("\n" + "=" * 35 + "\n")

# ===== 選螢幕 =====
with mss.mss() as sct:
    print("📺 可錄螢幕清單：")
    
    for idx, mon in enumerate(sct.monitors):
        if idx == 0:
            print(f"  [{idx}] 全螢幕：{mon['width']}x{mon['height']}")
        
        else:
            print(f"  [{idx}] 螢幕 {idx}：{mon['width']}x{mon['height']}")
    
    while True:
        monitor_index = input("\n選擇錄影螢幕 = ")
        
        if monitor_index.isdigit() and 0 <= int(monitor_index) < len(sct.monitors):
            monitor_index = int(monitor_index)
            break
        
        else:
            print("輸入錯誤，請重新輸入。")

monitor = mss.mss().monitors[monitor_index]
width, height = monitor['width'], monitor['height']

print("\n" + "=" * 35 + "\n")

# ===== 選音訊 =====
audio_devices = list_audio_devices(ffmpeg_path)

if not audio_devices:
    print("⚠️ 未偵測到任何音訊裝置")
    sys.exit(1)
    
selected_audio = choose_device(audio_devices)

print("\n" + "=" * 35 + "\n")

# ===== GPU 編碼 =====
nvenc_test = subprocess.run([ffmpeg_path, "-encoders"], capture_output = True, text = True)

if "hevc_nvenc" in nvenc_test.stdout:
    video_codec = "hevc_nvenc"
    preset = "default"
    print("✅ 使用 GPU H.265 (HEVC) 編碼")
    
elif "h264_nvenc" in nvenc_test.stdout:
    video_codec = "h264_nvenc"
    preset = "default"
    print("✅ 使用 GPU H.264 編碼")
    
else:
    video_codec = "libx265"
    preset = "ultrafast"
    print("⚠️ GPU NVENC 不可用，使用 CPU libx265 編碼")

print("\n" + "=" * 35 + "\n")

# ===== 執行 =====
if __name__ == "__main__":
    start_recording()

input("\n▶ 按 Enter 結束程式...")