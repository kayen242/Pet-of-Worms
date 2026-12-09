# 桌宠（Terraria 风格长直宠物）

三个独立小程序的源码与贴图。它们共用同一套"头跟鼠标、身子依次跟头"的链式运动模型。

| 文件夹            | 成品名            | 内容         |
| -------------- | -------------- | ---------- |
| `devourer/`    | DevourerPet    | 神明吞噬者，蓝紫配色 |
| `stardust/`    | ChunLongPet    | 星尘龙，两种体节交替 |
| `crawltipede/` | CrawltipedePet | 千足蜈蚣       |

**仓库里没有 Windows 的 `.exe`。** 原因：GitHub 的免费构建机器只有 macOS 和 Linux，没有 Windows。Windows 用户按下面的「路线 A」或「路线 B」自己解决，都很快。

---

# 一、Windows 用户怎么跑

## 路线 A：直接跑源码（最简单，两分钟）

**第 1 步：装 Python**

去 python.org 下载 Python 3.11 或更高版本。安装界面**务必勾选 `Add python.exe to PATH`**，然后一路下一步。

**第 2 步：下载仓库**

仓库页右上角绿色 `Code` 按钮 → `Download ZIP` → 解压到任意位置，比如 `D:\pets`。

解压后应该是这样，注意**每个 `.py` 必须和它的图片文件夹待在一起**：

```
D:\pets\Pet-of-Worms-main\
├── devourer\
│   ├── DevourerPet.py
│   └── dog_pet_png\          （16 张 png）
├── stardust\
│   ├── StardustPet.py
│   └── dragon_png\           （5 张 png）
└── crawltipede\
    ├── CrawltipedePet.py
    └── crawltipede_png\      （8 张 png）
```

**第 3 步：装依赖**

按 `Win + R`，输入 `cmd` 回车，在黑窗口里执行：

```
pip install PySide6
```

等它跑完。

**第 4 步：启动**

进入某个宠物的文件夹，比如：

```
cd /d D:\pets\Pet-of-Worms-main\devourer
python DevourerPet.py
```

宠物就出来了，会跟着鼠标跑。另外两个同理，只要把文件夹名和脚本名换成 `stardust` / `StardustPet.py` 或 `crawltipede` / `CrawltipedePet.py`。

## 路线 A+：做成双击启动

不想每次开黑窗口，就在宠物文件夹里新建一个文本文件，名字改成 `启动.bat`（扩展名必须是 `.bat`，不是 `.txt`），内容写：

```
@echo off
cd /d "%~dp0"
start "" pythonw "%~dp0DevourerPet.py"
```

`pythonw` 是随 Python 一起装的无窗口版本，不会留黑框。如果你的电脑提示找不到 `pythonw`，把它换成 `pyw -3`：

```
start "" pyw -3 "%~dp0DevourerPet.py"
```

`%~dp0` 表示"这个 bat 所在的文件夹"，所以整个文件夹可以随便挪位置，不用改脚本。

## 路线 B：自己打成 exe

已经装了 Python 的前提下，打开 cmd，进入到某个宠物文件夹：

```
cd /d D:\pets\Pet-of-Worms-main\devourer
pip install pyinstaller
python -m PyInstaller --onefile --windowed --name DevourerPet --add-data "dog_pet_png;dog_pet_png" DevourerPet.py
```

**`--add-data` 中间那个分号 `;` 是 Windows 专用，不能写成冒号。** macOS 和 Linux 用冒号，写错了会报错。

跑完在 `devourer\dist\` 里得到 `DevourerPet.exe`，约 46 MB。这是个单文件，Python 和 Qt 都封在里面了，可以单独复制到桌面双击，不用带 png 文件夹。

另外两个照葫芦画瓢，改三处名字就行：

| 宠物  | 脚本                  | 贴图文件夹             | 命令里的 `--name`    |
| --- | ------------------- | ----------------- | ---------------- |
| 神吞  | `DevourerPet.py`    | `dog_pet_png`     | `DevourerPet`    |
| 星尘龙 | `StardustPet.py`    | `dragon_png`      | `ChunLongPet`    |
| 蜈蚣  | `CrawltipedePet.py` | `crawltipede_png` | `CrawltipedePet` |

---

# 二、macOS / Linux 用户怎么跑

**不用自己打包，仓库已经配置好了自动构建，直接用现成产物。**

## 下载

1. 打开仓库页，点顶部 `Actions`
2. 点左侧 `build-pets`，选最近一次带绿色对勾的运行
3. 页面**拉到最底部**，`Artifacts` 区域有两个压缩包：
   - `pets-macos-latest` → Mac 用
   - `pets-ubuntu-latest` → Linux 用
4. 点名字下载，得到 zip。注意**必须先登录 GitHub 才能下载**，未登录点不动。

## Mac 上使用

解压 zip，会看到四个东西：

```
DevourerPet.app       ← 应用本体，双击不了，见下
DevourerPet           ← 同名的裸二进制，命令行用，可以删
ChunLongPet.app
ChunLongPet
CrawltipedePet.app
CrawltipedePet
```

把 `.app` 拖进「应用程序」文件夹。**第一次打开必须右键 → 打开 → 再点「打开」**，不能双击。双击会被 macOS 拦住，提示"无法验证开发者"，这是没做代码签名的正常现象，允许一次之后就正常了。

那个同名的无后缀文件是 `.app` 内部二进制的副本，属于打包工具的冗余，删掉不影响使用，能省一半体积。

## Linux 上使用

解压后是三个无后缀的可执行文件。**默认没有执行权限**，必须先给：

```
chmod +x DevourerPet ChunLongPet CrawltipedePet
```

然后 `./DevourerPet` 启动。

**必须是 X11 会话。** Wayland 桌面下程序读不到全局鼠标坐标，宠物只会待在原地。登录界面选 "Ubuntu on Xorg" 之类的选项即可。

---

# 三、把这份代码传到自己的 GitHub 上

如果你想自己建仓库跑构建，完整步骤：

## 第 1 步：建仓库

登录 github.com，右上角 `+` → `New repository`。名字随便，可见性选 **Public**。下面三个选项（README / .gitignore / license）**全部保持关闭**，因为包里已经带了。点 `Create repository`。

选 Public 是为了构建时间免费无限；私有仓库每月 2000 分钟，Mac 机器按 10 倍计费，跑一次要吃掉一百分钟左右。

## 第 2 步：上传文件

目标很明确：**最终仓库里要有 37 个文件**。本地这个文件夹现在正好是 37 个，上传完成后也必须是 37 个。

新仓库页面有个蓝色框 `Quick setup`，框里有一句 `Get started by ... or uploading an existing file`，点其中的 `uploading an existing file`。

然后打开本地这个文件夹，全选里面的内容拖进网页。

**注意：网页拖拽会跳过 `.github` 和 `.gitignore` 这两个以点开头的项目，它们拖不进去。** 这是浏览器的限制，所以这一步拖完列表里只有 35 个文件，少的那 2 个不能靠拖，只能在下一步手动新建。

看到 35 不用慌，也别反复重拖，直接点底部 `Commit changes` 提交，进第 3 步补齐。补完之后总数才是 37，核对放在第 4 步统一做。

## 第 3 步：手动补两个点文件

**① 建 `.gitignore`**（这个已经跳过，必须补）

仓库页点 `Add file` → `Create new file`，文件名栏输入：

```
.gitignore
```

内容粘贴：

```
dist/
build/
out/
specs/
__pycache__/
*.spec
.DS_Store
```

底部 `Commit changes` → 弹窗里再点一次 `Commit changes`（保持默认的 `Commit directly to the main branch`）。

**② 建 `.github/workflows/build.yml`**（这个才是自动构建的开关，缺了它 Actions 什么都不会跑）

再点 `Add file` → `Create new file`，文件名栏输入完整的：

```
.github/workflows/build.yml
```

输入斜杠 `/` 时 GitHub 会自动把它拆成目录层级，不用先建文件夹。内容粘贴：

```yaml
name: build-pets

on:
  workflow_dispatch:
  push:
    branches: [ main ]

jobs:
  build:
    name: build on ${{ matrix.os }}
    runs-on: ${{ matrix.os }}
    strategy:
      fail-fast: false
      matrix:
        os: [ macos-latest, ubuntu-latest ]

    steps:
      - name: 取出仓库文件
        uses: actions/checkout@v4

      - name: 安装 Python 3.11
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: 打包
        shell: bash
        run: bash build_all.sh

      - name: 上传成品
        uses: actions/upload-artifact@v4
        with:
          name: pets-${{ matrix.os }}
          path: out/**
          if-no-files-found: error
          retention-days: 30
```

提交。**这一次提交会立刻触发构建**，因为配置里有 `push` 触发器，不用手点。

## 第 4 步：核对文件总数（关键，必须是 37）

35 个靠拖拽 + 2 个手动建 = **37 个**。这是唯一需要记住的数字，也是判断仓库是否完整的唯一标准。

对不上就以这张表逐项查：

| 位置             | 应该有几个  | 里面是什么                                              |
| -------------- | ------ | -------------------------------------------------- |
| `devourer/`    | 17     | `DevourerPet.py` + `dog_pet_png/` 里 16 张 png       |
| `stardust/`    | 6      | `StardustPet.py` + `dragon_png/` 里 5 张 png         |
| `crawltipede/` | 9      | `CrawltipedePet.py` + `crawltipede_png/` 里 8 张 png |
| 根目录            | 3      | `build_all.sh`、`README.md`、`requirements.txt`      |
| 手动建            | 2      | `.gitignore`、`.github/workflows/build.yml`         |
| **合计**         | **37** |                                                    |

17 + 6 + 9 + 3 + 2 = 37。

**为什么必须对得上：** 少一个 png 程序不会崩，但某个部位会变成空白，或者启动时打印 `[WARN] missing asset: xxx`；少了 `build.yml` 则 Actions 页面永远是空的，点了也没反应。数量对了才说明齐全。

给个自查用的命令，在仓库页按 `.` 打开网页版编辑器，能直接看到所有文件树。

## 第 5 步：等构建

提交后几秒，顶部 `Actions` 标签会出现一个黄点转圈的 `build-pets`。点进去能看到两条任务：`build on macos-latest`、`build on ubuntu-latest`。3~6 分钟后两条都变绿勾。

变红就是失败了，点进去看日志，把报错截图发出来。

## 第 6 步：下载成品

点进绿色那一次运行，页面拉到最底部 `Artifacts`，两个包按上面「二、macOS / Linux 用户怎么跑」的说明使用。

产物保留 30 天，过期自动删除。想要文件长期留着就下载到本地。

---

# 四、在自己的 Mac / Linux 上打包

不想用 GitHub，也可以在本机跑。

## 用什么环境

**不是 PowerShell。** PowerShell 是 Windows 的东西，Mac 和 Linux 上没有。

| 系统    | 打开哪个                                    | 提示符长什么样           |
| ----- | --------------------------------------- | ----------------- |
| macOS | 「终端」App（Terminal），默认 zsh                | `用户名@MacBook ~ %` |
| Linux | 「终端」（Terminal / GNOME Terminal），默认 bash | `用户名@主机:~$`       |

**conda 不是必需品。** 脚本只要求命令行里有个叫 `python3` 的程序，系统自带的就够用（macOS 需要先装 Xcode 命令行工具，一般第一次运行会提示你装）。

如果你本来就装了 Anaconda / Miniconda，并且 `python3` 指向的是 conda 环境，也能跑，但建议先激活一次，避免环境混乱：

```
conda activate base
```

如果你不放心 conda 环境缺包，可以直接指定用系统 Python，脚本支持这样传：

```
PYTHON=/usr/bin/python3 bash build_all.sh
```

## 执行

进入项目文件夹，运行一行：

```
cd ~/Downloads/Pet-of-Worms-main
bash build_all.sh
```

脚本会自动装 PySide6 和 PyInstaller，然后依次打三个包，全程约 5~10 分钟。

## 成品在哪（绝对路径）

成品都落在**项目文件夹下的 `out/`** 里。假设你把项目放在 `~/Downloads/Pet-of-Worms-main`，那么：

```
~/Downloads/Pet-of-Worms-main/out/          ← 成品，要的就是这里
~/Downloads/Pet-of-Worms-main/dist/         ← 中间产物，可删
~/Downloads/Pet-of-Worms-main/build/        ← 中间产物，可删
~/Downloads/Pet-of-Worms-main/specs/        ← 中间产物，可删
```

`out/` 里面具体是：

```
macOS：
  DevourerPet.app
  DevourerPet
  ChunLongPet.app
  ChunLongPet
  CrawltipedePet.app
  CrawltipedePet

Linux：
  DevourerPet
  ChunLongPet
  CrawltipedePet
```

想直接打开这个文件夹：

- Mac：`open ~/Downloads/Pet-of-Worms-main/out`
- Linux：`xdg-open ~/Downloads/Pet-of-Worms-main/out`

## 需要什么版本

Python 3.11 或更高。macOS 建议用 python.org 的安装包，不要用系统自带的旧版 python2。Linux 用系统 `python3` 一般就是 3.10 以上。

---

# 五、已知限制

- **Linux 只能用 X11**。Wayland 下读不到全局鼠标位置，追踪失效。
- **macOS 产物未签名**，首次打开要右键 → 打开。
- 自动构建只出 **Apple Silicon（M 系列芯片）** 的 Mac 包。Intel 芯片的 Mac 需要在 Intel 机器上本地跑一次 `bash build_all.sh`。
- 高 DPI 缩放（150%、200%）下如果出现位置偏移，属坐标换算问题。
- 三个程序都没有托盘图标，右键宠物可以呼出控制面板。

---

# 六、常见问题

**全部上传完了，但总数不是 37 个？**
先看缺的是哪一层：`devourer` 该有 17、`stardust` 该有 6、`crawltipede` 该有 9、根目录散文件 3 个（`build_all.sh`、`README.md`、`requirements.txt`）、手动建 2 个（`.gitignore`、`build.yml`）。缺哪块就进对应文件夹把内容再拖一次，或单独新建。33/35 这种中途数字不用管，只看最后是不是 37。

**`Add file` → `Create new file` 里输入 `.github/workflows/build.yml` 没反应？**
先输 `.github`，按 `/` 会出现目录提示，一层层输下去。实在不行就分两次建：先建 `.github/workflows/` 目录（用 `Create new file` 输 `.github/workflows/temp.txt` 提交，再删掉），再建真正的 `build.yml`。

**Actions 里看不到 build-pets？**
说明 `build.yml` 没传对位置。它必须在 `.github/workflows/` 下，多一层或少一层都不会被识别。点 `Code` 看文件列表，路径应该正好是 `.github/workflows/build.yml`。

**Actions 跑完是红叉？**
点进去看哪一步失败。最常见是脚本权限问题，在仓库里对 `build_all.sh` 点进去，右上角铅笔旁能看到文件模式，或临时改一行：把 workflow 里的 `run: bash build_all.sh` 改成 `run: chmod +x build_all.sh && bash build_all.sh`。

**打完包找不到 `out/`？**
脚本最后的输出会列出三个文件名。如果报错中断，`out/` 可能是空的，往上翻日志找第一个 `ERROR`。

**成品为什么这么大？**
`--onefile` 把 Python 解释器和整个 Qt 都塞进单个文件，46 MB 左右是正常体积。Mac 那边每个项目还会多出一个裸二进制，删掉不影响。
