#!/usr/bin/env python3
"""
个人日程提醒软件 - 启动脚本
跨平台启动器，自动检查依赖并启动主程序
"""

import sys
import os
import subprocess
import platform


def check_python_version():
    """检查Python版本"""
    required_version = (3, 6)
    current_version = sys.version_info

    if current_version < required_version:
        print(f"错误: Python版本需要 {required_version[0]}.{required_version[1]} 或更高")
        print(f"当前版本: {current_version[0]}.{current_version[1]}.{current_version[2]}")
        return False
    return True


def check_tkinter():
    """检查Tkinter是否可用"""
    try:
        import tkinter
        return True
    except ImportError as e:
        print(f"错误: Tkinter不可用 - {e}")
        print("请安装Tkinter:")
        if platform.system() == "Windows":
            print("  Tkinter通常随Python一起安装")
        elif platform.system() == "Darwin":  # macOS
            print("  brew install python-tk")
        elif platform.system() == "Linux":
            print("  Ubuntu/Debian: sudo apt-get install python3-tk")
            print("  Fedora: sudo dnf install python3-tkinter")
            print("  Arch: sudo pacman -S tk")
        return False


def install_optional_dependencies():
    """安装可选依赖"""
    print("可选依赖: tkcalendar (更好的日历控件)")
    print("安装命令: pip install tkcalendar")
    choice = input("是否安装? (y/n): ").lower()
    if choice == 'y':
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "tkcalendar"])
            print("安装成功!")
            return True
        except subprocess.CalledProcessError as e:
            print(f"安装失败: {e}")
            return False
    return False


def update_main_for_tkcalendar():
    """更新主程序以使用tkcalendar"""
    try:
        import tkcalendar
        print("检测到tkcalendar，启用增强日历控件...")

        # 这里可以添加代码来修改main.py以使用tkcalendar
        # 目前仅提示
        print("注意: 需要手动修改main.py以使用tkcalendar.Calendar")
        return True
    except ImportError:
        return False


def main():
    """主函数"""
    print("=" * 50)
    print("个人日程提醒软件 - 启动器")
    print("=" * 50)

    # 检查Python版本
    if not check_python_version():
        sys.exit(1)

    # 检查Tkinter
    if not check_tkinter():
        sys.exit(1)

    # 询问是否安装可选依赖
    if len(sys.argv) > 1 and sys.argv[1] == "--install-optional":
        install_optional_dependencies()

    # 检查当前目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    main_script = os.path.join(script_dir, "main.py")

    if not os.path.exists(main_script):
        print(f"错误: 找不到主程序 {main_script}")
        sys.exit(1)

    print(f"主程序: {main_script}")
    print(f"工作目录: {script_dir}")
    print("-" * 50)

    # 检查数据目录
    data_file = os.path.join(script_dir, "todos.json")
    if not os.path.exists(data_file):
        print("提示: 首次运行，将创建新的数据文件")
    else:
        print("找到现有数据文件")

    # 启动主程序
    print("启动主程序...")
    print("=" * 50)

    try:
        # 切换到脚本目录
        os.chdir(script_dir)

        # 导入并运行主程序
        import importlib.util
        spec = importlib.util.spec_from_file_location("main", main_script)
        module = importlib.util.module_from_spec(spec)

        # 设置必要的模块属性
        sys.modules["main"] = module

        # 执行模块
        spec.loader.exec_module(module)

        # 调用main函数
        if hasattr(module, "main"):
            module.main()
        else:
            print("错误: main.py中没有找到main()函数")
            sys.exit(1)

    except Exception as e:
        print(f"启动失败: {e}")
        import traceback
        traceback.print_exc()

        # 尝试直接运行
        print("\n尝试直接运行...")
        try:
            subprocess.run([sys.executable, main_script])
        except Exception as e2:
            print(f"直接运行也失败: {e2}")
            sys.exit(1)


if __name__ == "__main__":
    main()