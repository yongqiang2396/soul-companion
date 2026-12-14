#!/bin/bash
# Soul Companion APK 构建脚本
# 用法: ./build_apk.sh [clean|debug|release]

set -e

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

CMD="${1:-debug}"

echo "========================================="
echo "Soul Companion APK Builder"
echo "Project: $PROJECT_DIR"
echo "Command: $CMD"
echo "========================================="

# 检查 buildozer
if ! command -v buildozer &> /dev/null; then
    echo "❌ buildozer 未安装"
    echo "请运行: pip install --user buildozer"
    echo "并添加 ~/.local/bin 到 PATH"
    exit 1
fi

# 检查 Java
if ! command -v java &> /dev/null; then
    echo "❌ Java 未安装"
    echo "请运行: sudo apt install openjdk-17-jdk"
    exit 1
fi

case "$CMD" in
    clean)
        echo "🧹 清理构建缓存..."
        buildozer android clean
        rm -rf .buildozer bin
        echo "✅ 清理完成"
        ;;
    debug)
        echo "🔨 构建 Debug APK..."
        buildozer -v android debug
        echo ""
        echo "✅ 构建完成！"
        ls -lh bin/*.apk 2>/dev/null || echo "未找到 APK 文件"
        ;;
    release)
        echo "🔨 构建 Release APK（需配置签名）..."
        # 临时修改 spec
        sed -i 's/android.debug = True/android.debug = False/' buildozer.spec
        buildozer -v android release
        sed -i 's/android.debug = False/android.debug = True/' buildozer.spec
        echo ""
        echo "✅ Release 构建完成！"
        ls -lh bin/*.apk 2>/dev/null || echo "未找到 APK 文件"
        ;;
    install)
        # 安装最新的 debug apk 到连接的设备
        APK=$(ls -t bin/*debug*.apk 2>/dev/null | head -1)
        if [ -z "$APK" ]; then
            echo "❌ 未找到 debug APK，请先构建"
            exit 1
        fi
        echo "📱 安装 $APK 到设备..."
        adb install -r "$APK"
        echo "✅ 安装完成"
        ;;
    logcat)
        # 查看应用日志
        adb logcat -s python:V "*:S" | grep -E "(Soul|APP|Brain|Memory|Humanizer|Waker|Transport|LLM)"
        ;;
    *)
        echo "用法: $0 [clean|debug|release|install|logcat]"
        echo "  clean   - 清理构建缓存"
        echo "  debug   - 构建 Debug APK (默认)"
        echo "  release - 构建 Release APK"
        echo "  install - 安装最新 Debug APK 到手机"
        echo "  logcat  - 查看应用日志"
        exit 1
        ;;
esac