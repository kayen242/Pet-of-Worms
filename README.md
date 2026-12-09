# 桌宠（Terraria 风格长直宠物）

三个桌面宠物，共用同一套链式跟随运动模型：

| 目录 | 成品名 | 说明 |
|---|---|---|
| `devourer/` | DevourerPet | 神明吞噬者（紫金配色） |
| `stardust/` | ChunLongPet | 星尘龙，体节 1/2 交替 |
| `crawltipede/` | CrawltipedePet | 千足蜈蚣 |

Windows 的 `.exe` 不放进仓库（体积大且每次构建自动生成）。这里只放源码和贴图。

---

## 方法一：GitHub 自动打包（不需要 Mac）

1. 登录 github.com，右上角 `+` → `New repository`
2. 名字随便填，选 **Public**，点 `Create repository`
3. 在新仓库页面点 `uploading an existing file`
4. 把本文件夹**里面的全部内容**拖进网页（包括 `.github` 文件夹）
5. 底部点 `Commit changes`
6. 顶部点 `Actions` → 左侧 `build-pets` → 右侧 `Run workflow` → 绿色按钮
7. 等 3~6 分钟，出现绿色对勾后点进去
8. 页面最下方 `Artifacts` 里下载：
   - `pets-macos-latest` → Mac 版
   - `pets-ubuntu-latest` → Linux 版

下载下来是 zip，解压后：
- Mac：得到 `DevourerPet.app` 等三个应用。**首次打开要右键 → 打开**（未签名，双击会被拦）
- Linux：得到三个可执行文件，先执行一次 `chmod +x DevourerPet` 给运行权限

---

## 方法二：在自己的 Mac / Linux 上打包

打开终端，进入本文件夹，执行一行：

```bash
bash build_all.sh
```

脚本会自动装依赖（PySide6、PyInstaller）并打包，成品在 `out/` 目录。

需要 Python 3.11 或更高版本。macOS 可用 `python.org` 的安装包，Linux 用系统自带的 `python3`。

---

## 已知限制

- **Linux 必须用 X11 会话**。Wayland 桌面下程序读不到全局鼠标坐标，追踪功能会失效。
- **macOS 产物未签名**，首次打开需要右键 → 打开，绕过 Gatekeeper。
- 目前的构建只出 **Apple Silicon（M 系列）** 的 Mac 包。Intel Mac 需要在 Intel 机器上单独构建。
- 高 DPI 缩放（150%、200%）下如出现偏移，属坐标换算问题，可反馈调整。

---

## 常见问题

**拖不上 `.github` 文件夹？**
改用网页手动建文件：`Add file` → `Create new file`，文件名输入 `.github/workflows/build.yml`，把 `build.yml` 的内容粘进去，提交即可。

**Actions 里点不了 Run workflow？**
先确认 `.github/workflows/build.yml` 确实上传成功了。也可以随便改一次 README 提交，push 会自动触发构建。

**成品太大？**
`--onefile` 会把 Python 和 Qt 全部打进单文件，40~50MB 是正常体积。