# gif转MP4（作者：小庄-Python办公）
![img.png](img.png)

一个基于 PyQt5 的桌面工具，支持拖拽/多选 GIF，一键批量转换为 MP4。内部调用 ffmpeg，输出兼容常见播放器（`yuv420p`、偶数分辨率、`faststart`）。

## 功能特性
- 拖拽/多选 `.gif` 到列表，支持拖拽文件夹递归识别
- 输入或浏览选择 `ffmpeg.exe` 路径（留空使用系统 `PATH`）
- 一键批量转换为同名 `.mp4`，输出与源文件同目录
- 后台线程转换，界面不中断，实时状态提示
- 自动过滤重复与非 GIF 文件

## 环境要求
- Python 3.8+
- Windows（其他系统可用，但需正确配置 ffmpeg 可执行路径）
- 依赖：`PyQt5`（见下方安装）与外部 `ffmpeg`

## 安装
```bash
pip install -r requirements.txt
```
- ffmpeg 安装与配置：
  - 将 ffmpeg 加入系统 `PATH`，确保终端可运行 `ffmpeg -version`
  - 或在应用界面的“ffmpeg路径”输入框中填写 `ffmpeg.exe` 的完整路径（示例：`C:\ffmpeg\bin\ffmpeg.exe`）或点击“选择ffmpeg.exe”浏览选择

## 运行
```bash
python gif_to_mp4_gui.py
```

## 使用说明
1. 在顶部“ffmpeg路径”中填写或选择 `ffmpeg.exe`（留空走系统 `PATH`）
2. 通过“选择GIF”或直接拖拽 GIF/文件夹到列表中
3. 点击“转换”，状态区显示“开始转换/转换成功/转换失败/转换异常”
4. 输出规则：`xxx.gif` → 同目录下 `xxx.mp4`（存在则覆盖）

## 转换参数说明
- `-pix_fmt yuv420p`：提升兼容性，便于在各类播放器/平台播放
- `scale=trunc(iw/2)*2:trunc(ih/2)*2`：将奇数分辨率调整为偶数，避免编码失败
- `-movflags faststart`：优化网络加载体验，首帧更快

## 常见问题
- 未检测到 ffmpeg：
  - 确认 `ffmpeg -version` 可在终端执行
  - 或在界面中填写实际 `ffmpeg.exe` 的路径
- MP4 无法播放：
  - 使用了 `yuv420p` 与偶数分辨率，一般可正常播放；若仍异常，请检查源 GIF 是否损坏或尝试重新导出
- 转换失败：
  - 查看状态区提示；可能是权限、路径中包含特殊字符或磁盘空间不足

## 目录结构
- `gif_to_mp4_gui.py`：主界面与转换逻辑
- `requirements.txt`：Python 依赖（PyQt5）

## 代码位置速览（便于二次开发）
- 路径输入与浏览：`GIFtoMP4/gif_to_mp4_gui.py:57-68,86,95-99`
- ffmpeg 路径解析与检测：`GIFtoMP4/gif_to_mp4_gui.py:105-121,169-174`
- 转换线程与命令参数：`GIFtoMP4/gif_to_mp4_gui.py:6-13,21-26`
- 拖拽/列表管理：`GIFtoMP4/gif_to_mp4_gui.py:49-55,149-167,134-148`

## 作者
- 小庄-Python办公
