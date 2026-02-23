# 🏗 架構概覽 (Architecture Overview)

## 🔁 錄影工作流程 (Recording Workflow)

此錄影流程專為穩定與長時間錄影設計。  
The recording pipeline is designed for stability and long-duration operation.

### 步驟 1 — 初始化 (Step 1 — Initialization)
- 載入設定檔 / Load configuration
- 驗證 FFmpeg 路徑 / Validate FFmpeg path
- 建立輸出資料夾 / Prepare output directory
- 檢查 NVENC 編碼可用性 / Check NVENC availability

### 步驟 2 — 環境檢測 (Step 2 — Environment Detection)
- 使用 `mss` 偵測螢幕 / Detect monitor via `mss`
- 使用 FFmpeg DirectShow 偵測音訊裝置 / Detect audio devices via FFmpeg DirectShow
- 決定編碼優先順序 / Determine encoder priority:
  - HEVC NVENC
  - H264 NVENC
  - CPU fallback

### 步驟 3 — 開始錄影 (Step 3 — Recording Execution)
- 啟動 FFmpeg 子程序 / Launch FFmpeg subprocess
- 開啟 Windows 防休眠 / Enable Windows sleep prevention
- 即時系統監控 / Start real-time system monitoring:
  - CPU 使用率 / CPU usage
  - GPU 使用率 / GPU usage
  - 磁碟空間 / Disk space
  - FPS 計算 / FPS estimation

### 步驟 4 — 分段錄影 (Step 4 — Segmented Recording)
- 自動切割為 15 分鐘檔案 / Split into 15-minute segments
- 降低檔案損毀風險 / Reduce corruption risk
- 提高異常恢復能力 / Improve failure recovery

### 步驟 5 — 後處理（選擇性） (Step 5 — Post Processing, Optional)
- 合併分段檔案 / Merge segments
- 影片流複製 / Video stream copy
- 音訊重新封裝以修正時間戳 / Audio re-mux to correct timestamps
- 選擇性刪除分段檔案 / Optional segment cleanup

---

# 🛡 穩定性設計 (Reliability Model)

系統依照三層保護原則設計：  
This system is designed around three protection layers:

### 1️⃣ 檔案保護 / File Protection
分段錄影可避免整段錄影全部丟失。  
Segmented recording prevents total loss.

### 2️⃣ 資源保護 / Resource Protection
持續磁碟監控可避免系統卡死。  
Continuous disk monitoring prevents system freeze.

### 3️⃣ 系統保護 / System Protection
防休眠確保錄影不中斷。  
Sleep prevention ensures uninterrupted recording.

---

# 📊 執行時監控 (Runtime Monitoring)

錄影期間系統會顯示：  
During recording, the system displays:

- 已錄時間 / Elapsed time
- 實時 FPS / Real-time FPS
- CPU 使用率 / CPU usage
- GPU 使用率 / GPU usage
- 可用磁碟空間 / Free disk space

目標是保持 **透明與可預測** 的錄影行為。  
The goal is operational transparency and predictable behavior.

---

# 🎯 核心設計理念 (Core Design Philosophy)

本專案遵循責任分離原則：  
This project follows a strict separation of responsibility:

> **Python = 控制與安全監控 / Orchestration & Safety Control**  
> **FFmpeg = 媒體處理引擎 / Media Processing Engine**

取代自行重寫編碼流程，本專案利用：  
Instead of reinventing encoding logic, the project leverages:

- FFmpeg 高效處理影音 / FFmpeg for performance
- Python 自動化控制 / Python for automation
- 作業系統保護確保穩定性 / OS-level protection for stability

---

# 🔧 技術設計決策 (Technical Design Decisions)

### 1️⃣ 為何使用 FFmpeg？ / Why use FFmpeg instead of custom encoding?
- 穩定且經過生產驗證 / Stable and production-proven
- 支援 NVENC GPU 加速 / Supports NVENC hardware acceleration
- 支援 DirectShow 音訊擷取 / Supports DirectShow audio capture
- 減少 Python 的處理負荷 / Reduces processing load on Python

### 2️⃣ 為何分段錄影？ / Why segmented recording?
- 長時間錄影單一檔案易損毀 / Long-duration recording may corrupt
- 中斷時易造成全部錄影丟失 / Fail during container finalization
- 解決方案：
  - 自動 15 分鐘分段 / Automatic 15-minute segmentation
  - 可選後續合併 / Optional post-session merge
  - 保留影片流，音訊重新封裝 / Video stream copy + audio re-mux

### 3️⃣ 為何監控磁碟空間？ / Why disk space monitoring?
- 防止系統因磁碟滿而卡死 / Prevent system freeze
- 設計：
  - 每秒檢查磁碟可用空間 / Check disk space every second
  - 可用空間 < 1GB 自動停止 / Auto-stop when free space < 1GB
  - 保護系統穩定 / Prevent system-level instability

### 4️⃣ GPU 編碼自動偵測 / GPU encoder auto-detection
- 啟動時檢查：
  - `hevc_nvenc` → 優先 HEVC / H.265
  - `h264_nvenc` → 次選 H.264
  - 無 NVENC → CPU fallback
- 目標：
  - 降低 CPU 使用 / Reduce CPU usage
  - 降低溫度 / Lower heat
  - 提升長時間穩定性 / Improve long-duration stability

---

# 🧠 技術挑戰 (Technical Challenges Solved)
- 避免合併時 FFmpeg 時間戳漂移 / Prevented FFmpeg timestamp drift
- 避免分段錄影造成檔案損毀 / Avoid corrupted files during segmented recording
- 防止 Windows 休眠中斷錄影 / Prevent Windows sleep interruption
- 偵測 NVENC 可用性 / Handle NVENC availability detection
- 解析 DirectShow 音訊裝置 / Parse DirectShow audio devices via regex

---

# 👨‍💻 專案目的 (Project Purpose)

此工具設計目標：  
This tool was designed for:

- 長時間穩定錄影 / Long-duration stability
- 資源感知 / Resource-aware recording
- 自動化工作流程 / Automation-focused workflows

優先 **穩定性而非 GUI 便利性**。  
Prioritizes reliability over GUI convenience.

---

# 🏁 結語 (Conclusion)

這不只是 CLI 錄影工具。  
This is not just a CLI recorder.

它是 **穩定導向、資源感知、可自動化的 Windows 長時間錄影系統**，適合需要長時間錄製的工作環境。  
It is a **stability-focused, resource-aware, automation-ready recording system** designed for long-duration workloads on Windows.
