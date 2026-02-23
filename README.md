---

# 🏗 架構概覽

## 🔁 錄影工作流程

此錄影流程專為穩定與長時間錄影設計。

### 步驟 1 — 初始化
- 載入設定檔
- 驗證 FFmpeg 路徑
- 建立輸出資料夾
- 檢查 NVENC 編碼可用性

### 步驟 2 — 環境檢測
- 使用 `mss` 偵測螢幕
- 使用 FFmpeg DirectShow 偵測音訊裝置
- 決定編碼優先順序：
  - HEVC NVENC
  - H264 NVENC
  - CPU fallback

### 步驟 3 — 開始錄影
- 啟動 FFmpeg 子程序
- 開啟 Windows 防休眠
- 即時系統監控：
  - CPU 使用率
  - GPU 使用率
  - 磁碟空間
  - FPS 計算

### 步驟 4 — 分段錄影
- 自動切割為 15 分鐘檔案
- 降低檔案損毀風險
- 提高異常恢復能力

### 步驟 5 — 後處理（選擇性）
- 合併分段檔案
- 影片流複製
- 音訊重新封裝以修正時間戳
- 選擇性刪除分段檔案

---

# 🛡 穩定性設計

系統依照三層保護原則設計：

### 1️⃣ 檔案保護
分段錄影可避免整段錄影全部丟失。

### 2️⃣ 資源保護
持續磁碟監控可避免系統卡死。

### 3️⃣ 系統保護
防休眠確保錄影不中斷。

---

# 📊 執行時監控

錄影期間系統會顯示：

- 已錄時間
- 實時 FPS
- CPU 使用率
- GPU 使用率
- 可用磁碟空間

目標是保持 **透明與可預測** 的錄影行為。

---

# 🎯 核心設計理念

本專案遵循責任分離原則：

> **Python = 控制與安全監控**  
> **FFmpeg = 媒體處理引擎**

取代自行重寫編碼流程，本專案利用：

- FFmpeg 高效處理影音
- Python 自動化控制
- 作業系統保護確保穩定性

---

# 🏁 結語

這不只是 CLI 錄影工具。

它是 **穩定導向、資源感知、可自動化的 Windows 長時間錄影系統**，適合需要長時間錄製的工作環境。

---

# 🏗 Architecture Overview

## 🔁 Recording Workflow

The recording pipeline is designed for stability and long-duration operation.

### Step 1 — Initialization
- Load configuration
- Validate FFmpeg path
- Prepare output directory
- Check NVENC availability

### Step 2 — Environment Detection
- Detect monitor via `mss`
- Detect audio devices via FFmpeg DirectShow
- Determine encoder priority:
  - HEVC NVENC
  - H264 NVENC
  - CPU fallback

### Step 3 — Recording Execution
- Launch FFmpeg subprocess
- Enable Windows sleep prevention
- Start real-time system monitoring:
  - CPU usage
  - GPU usage
  - Disk space
  - FPS estimation

### Step 4 — Segmented Recording
- Split into 15-minute segments
- Reduce corruption risk
- Improve failure recovery

### Step 5 — Post Processing (Optional)
- Merge segments
- Video stream copy
- Audio re-mux to correct timestamps
- Optional segment cleanup

---

# 🛡 Reliability Model

This system is designed around three protection layers:

### 1️⃣ File Protection
Segmented recording prevents total loss.

### 2️⃣ Resource Protection
Continuous disk monitoring prevents system freeze.

### 3️⃣ System Protection
Sleep prevention ensures uninterrupted recording.

---

# 📊 Runtime Monitoring

During recording, the system displays:

- Elapsed time
- Real-time FPS
- CPU usage
- GPU usage
- Free disk space

The goal is operational transparency and predictable behavior.

---

# 🎯 Core Design Philosophy

This project follows a strict separation of responsibility:

> **Python = Orchestration & Safety Control**  
> **FFmpeg = Media Processing Engine**

Instead of reinventing encoding logic, the project leverages:

- FFmpeg for performance
- Python for automation
- OS-level protection for stability

---

# 🏁 Conclusion

This is not just a CLI recorder.

It is a **stability-focused, resource-aware, automation-ready recording system** designed for long-duration workloads on Windows environments.

---
