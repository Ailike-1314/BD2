#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试自动化脚本的基本功能
"""

import sys
import os
from pathlib import Path

# 添加当前目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

def test_imports():
    """测试所有必要的导入"""
    print("测试Python包导入...")
    
    try:
        import cv2
        print("✓ OpenCV导入成功")
    except ImportError as e:
        print(f"✗ OpenCV导入失败: {e}")
        return False
    
    try:
        import pyautogui
        print("✓ PyAutoGUI导入成功")
    except ImportError as e:
        print(f"✗ PyAutoGUI导入失败: {e}")
        return False
    
    try:
        import win32gui
        print("✓ win32gui导入成功")
    except ImportError as e:
        print(f"✗ win32gui导入失败: {e}")
        return False
    
    try:
        import mss
        print("✓ mss导入成功")
    except ImportError as e:
        print(f"✗ mss导入失败: {e}")
        return False
    
    try:
        from PIL import Image
        print("✓ PIL导入成功")
    except ImportError as e:
        print(f"✗ PIL导入失败: {e}")
        return False
    
    print("所有必要的包导入成功！")
    return True

def test_game_path():
    """测试游戏路径"""
    print("\n测试游戏路径...")
    
    game_path = r"E:\Neowiz\Browndust2\Browndust2_10000001\BrownDust II.exe"
    
    if os.path.exists(game_path):
        print(f"✓ 游戏执行文件存在: {game_path}")
        return True
    else:
        print(f"✗ 游戏执行文件不存在: {game_path}")
        print("请检查游戏路径是否正确")
        return False

def test_images_directory():
    """测试图片目录"""
    print("\n测试图片目录...")
    
    images_dir = Path(__file__).parent / "images"
    
    if images_dir.exists():
        print(f"✓ images目录存在: {images_dir}")
        
        # 检查必要的图片文件
        touch_file = images_dir / "touch_to_start.png"
        house_file = images_dir / "house_icon.png"
        
        files_exist = True
        if not touch_file.exists():
            print(f"✗ 缺少文件: {touch_file.name}")
            files_exist = False
        else:
            print(f"✓ 文件存在: {touch_file.name}")
            
        if not house_file.exists():
            print(f"✗ 缺少文件: {house_file.name}")
            files_exist = False
        else:
            print(f"✓ 文件存在: {house_file.name}")
            
        return files_exist
    else:
        print(f"✗ images目录不存在: {images_dir}")
        print("请先运行 capture_screenshots.py 创建模板图片")
        return False

def test_script_import():
    """测试主脚本导入"""
    print("\n测试主脚本导入...")
    
    try:
        import bd2_automation
        print("✓ bd2_automation脚本导入成功")
        
        # 测试Config类
        config = bd2_automation.Config()
        print(f"✓ Config类创建成功")
        print(f"  游戏路径: {config.GAME_EXE_PATH}")
        print(f"  图片目录: {config.IMAGES_DIR}")
        
        # 测试GameAutomation类
        automation = bd2_automation.GameAutomation()
        print(f"✓ GameAutomation类创建成功")
        
        return True
    except Exception as e:
        print(f"✗ 脚本导入失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主测试函数"""
    print("=" * 60)
    print("棕色尘埃II自动化脚本 - 环境测试")
    print("=" * 60)
    
    tests_passed = 0
    total_tests = 4
    
    # 测试1: 包导入
    if test_imports():
        tests_passed += 1
    
    # 测试2: 游戏路径
    if test_game_path():
        tests_passed += 1
    
    # 测试3: 图片目录
    if test_images_directory():
        tests_passed += 1
    else:
        print("\n注意：缺少模板图片，请运行 capture_screenshots.py 创建")
    
    # 测试4: 脚本导入
    if test_script_import():
        tests_passed += 1
    
    print("\n" + "=" * 60)
    print(f"测试结果: {tests_passed}/{total_tests} 项通过")
    
    if tests_passed == total_tests:
        print("✓ 所有测试通过！可以运行 bd2_automation.py")
        print("\n运行命令:")
        print("  conda activate bd2auto")
        print("  python bd2_automation.py")
    else:
        print("✗ 部分测试失败，请根据上述提示修复问题")
        print("\n建议步骤:")
        print("1. 运行 capture_screenshots.py 创建模板图片")
        print("2. 检查游戏路径是否正确")
        print("3. 确保所有依赖包已安装")
    
    print("=" * 60)
    
    return tests_passed == total_tests

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)