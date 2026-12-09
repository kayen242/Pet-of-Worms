#!/usr/bin/env bash
# 一键打包脚本：macOS / Linux 通用
# 用法（在终端里）：bash build_all.sh
set -euo pipefail
cd "$(dirname "$0")"

PY="${PYTHON:-python3}"
if ! command -v "$PY" >/dev/null 2>&1; then
    echo "错误：没有找到 python3，请先安装 Python 3.11 或更高版本"
    exit 1
fi

echo "== 当前 Python =="
"$PY" --version

echo "== 安装依赖 =="
"$PY" -m pip install --upgrade pip
"$PY" -m pip install -r requirements.txt

# PyInstaller 的 --add-data 分隔符：macOS / Linux 用冒号（Windows 才是分号）
SEP=":"
mkdir -p out specs build dist

build() {
    local exe_name="$1" src_dir="$2" script="$3" assets="$4"
    # 必须用绝对路径：--specpath 会把相对路径解析成相对于 specs/ 目录
    local script_abs="$PWD/$src_dir/$script"
    local assets_abs="$PWD/$src_dir/$assets"
    echo "== 正在打包 $exe_name =="
    "$PY" -m PyInstaller \
        --noconfirm --clean --onefile --windowed \
        --name "$exe_name" \
        --distpath "dist/$exe_name" \
        --workpath "build/$exe_name" \
        --specpath "specs" \
        --add-data "$assets_abs${SEP}$assets" \
        "$script_abs"
    cp -R "dist/$exe_name/"* out/ 2>/dev/null || true
}

build DevourerPet    devourer    DevourerPet.py    dog_pet_png
build ChunLongPet    stardust    StardustPet.py    dragon_png
build CrawltipedePet crawltipede CrawltipedePet.py crawltipede_png

echo
echo "== 全部完成，成品在 out/ 目录： =="
ls -1 out