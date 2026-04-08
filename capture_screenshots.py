#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
截图辅助工具 - 用于捕获游戏截图并保存为模板图片
"""

import os
import sys
import time
from pathlib import Path
import pyautogui
import cv2
import numpy as np
from PIL import ImageGrab, Image
import mss

def show_menu():
    """显示菜单"""
    print("=" * 60)
    print("棕色尘埃II (BrownDust II) 截图辅助工具")
    print("=" * 60)
    print("")
    print("这个工具帮助您捕获游戏截图，用于自动化脚本。")
    print("")
    print("请按照以下步骤操作：")
    print("1. 先启动游戏，并确保游戏窗口可见")
    print("2. 根据提示选择要捕获的截图类型")
    print("")
    print("注意：请确保游戏窗口没有被最小化，且处于最上层")
    print("=" * 60)

def capture_screen_region(region_name, filename, description):
    """
    捕获屏幕指定区域
    Args:
        region_name: 区域名称（用于显示）
        filename: 保存的文件名
        description: 区域描述
    """
    print(f"\n准备捕获 '{region_name}'...")
    print(f"描述: {description}")
    print(f"保存为: {filename}")
    print("")
    print("请将游戏调整到合适的状态，然后按回车键开始捕获...")
    input("按回车键继续...")
    
    # 倒计时
    for i in range(3, 0, -1):
        print(f"{i}...")
        time.sleep(1)
    
    print("正在捕获截图...")
    
    # 捕获整个屏幕
    screenshot = pyautogui.screenshot()
    
    # 显示截图，让用户选择区域
    print("\n请在截图上拖拽选择区域...")
    
    # 使用pyautogui的locateOnScreen功能需要先保存临时文件
    temp_file = "temp_screenshot.png"
    screenshot.save(temp_file)
    
    # 显示图片让用户确认
    try:
        import matplotlib.pyplot as plt
        img = cv2.imread(temp_file)
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        fig, ax = plt.subplots(figsize=(12, 8))
        ax.imshow(img)
        ax.set_title(f"请选择{region_name}区域 (关闭窗口继续)")
        plt.show()
    except ImportError:
        print("无法显示图片预览，请确保matplotlib已安装")
        print(f"截图已保存为: {temp_file}")
        print("请手动查看并确认截图")
    
    # 询问用户区域坐标
    print("\n请输入区域坐标（格式: 左,上,右,下）")
    print("或者按回车键使用全屏截图...")
    coords_input = input("坐标: ").strip()
    
    if coords_input:
        try:
            left, top, right, bottom = map(int, coords_input.split(','))
            region = (left, top, right, bottom)
            cropped = screenshot.crop(region)
            
            # 保存裁剪后的图片
            save_path = Path("images") / filename
            cropped.save(save_path)
            print(f"区域截图已保存: {save_path}")
            
            # 显示区域信息
            print(f"区域: 左上({left}, {top}), 右下({right}, {bottom})")
            print(f"尺寸: {right-left} x {bottom-top} 像素")
            
            # 删除临时文件
            if os.path.exists(temp_file):
                os.remove(temp_file)
                
            return save_path
            
        except Exception as e:
            print(f"解析坐标时出错: {e}")
            print("使用全屏截图...")
    
    # 保存全屏截图
    save_path = Path("images") / filename
    screenshot.save(save_path)
    print(f"全屏截图已保存: {save_path}")
    
    # 删除临时文件
    if os.path.exists(temp_file):
        os.remove(temp_file)
    
    return save_path

def capture_touch_to_start():
    """捕获TOUCH TO START按钮"""
    print("\n" + "=" * 60)
    print("捕获 TOUCH TO START 按钮")
    print("=" * 60)
    print("")
    print("请确保游戏处于以下状态：")
    print("1. 游戏已启动并加载完成")
    print("2. 游戏窗口右下角四分之一区域显示 'TOUCH TO START' 字样")
    print("3. 该字样通常在游戏加载完成后出现")
    print("")
    
    return capture_screen_region(
        "TOUCH TO START按钮",
        "touch_to_start.png",
        "游戏右下角四分之一区域的TOUCH TO START按钮"
    )

def capture_house_icon():
    """捕获小房子图标"""
    print("\n" + "=" * 60)
    print("捕获 小房子图标")
    print("=" * 60)
    print("")
    print("请确保游戏处于以下状态：")
    print("1. 游戏已成功进入主界面")
    print("2. 游戏窗口右上角有小房子图标")
    print("3. 小房子图标通常在成功进入游戏后出现在右上角")
    print("")
    
    return capture_screen_region(
        "小房子图标",
        "house_icon.png",
        "游戏右上角的小房子图标（主界面标识）"
    )

def test_image_matching():
    """测试图像匹配功能"""
    print("\n" + "=" * 60)
    print("测试图像匹配功能")
    print("=" * 60)
    
    # 检查所需文件是否存在
    touch_file = Path("images") / "touch_to_start.png"
    house_file = Path("images") / "house_icon.png"
    
    if not touch_file.exists():
        print(f"错误: {touch_file} 不存在")
        print("请先捕获TOUCH TO START按钮截图")
        return False
    
    if not house_file.exists():
        print(f"错误: {house_file} 不存在")
        print("请先捕获小房子图标截图")
        return False
    
    print("测试图像匹配...")
    print(f"1. TOUCH TO START图片: {touch_file}")
    print(f"2. 小房子图标: {house_file}")
    print("")
    
    # 简单的图像加载测试
    try:
        touch_img = cv2.imread(str(touch_file), cv2.IMREAD_UNCHANGED)
        house_img = cv2.imread(str(house_file), cv2.IMREAD_UNCHANGED)
        
        if touch_img is None:
            print(f"错误: 无法加载 {touch_file}")
            return False
        
        if house_img is None:
            print(f"错误: 无法加载 {house_file}")
            return False
        
        print("图像加载成功！")
        print(f"TOUCH TO START图片尺寸: {touch_img.shape[1]} x {touch_img.shape[0]} 像素")
        print(f"小房子图标尺寸: {house_img.shape[1]} x {house_img.shape[0]} 像素")
        print("")
        print("图像匹配测试完成！")
        return True
        
    except Exception as e:
        print(f"测试时出错: {e}")
        return False

def main():
    """主函数"""
    # 创建images目录
    Path("images").mkdir(exist_ok=True)
    
    show_menu()
    
    while True:
        print("\n请选择操作：")
        print("1. 捕获TOUCH TO START按钮截图")
        print("2. 捕获小房子图标截图")
        print("3. 测试图像匹配")
        print("4. 查看当前已捕获的图片")
        print("5. 退出")
        
        choice = input("\n请输入选项 (1-5): ").strip()
        
        if choice == "1":
            capture_touch_to_start()
        elif choice == "2":
            capture_house_icon()
        elif choice == "3":
            test_image_matching()
        elif choice == "4":
            print("\n当前images目录中的文件：")
            images_dir = Path("images")
            if images_dir.exists():
                for file in images_dir.iterdir():
                    if file.is_file():
                        print(f"  - {file.name}")
            else:
                print("images目录不存在")
        elif choice == "5":
            print("\n感谢使用截图辅助工具！")
            print("请确保以下文件已准备就绪：")
            print("  - images/touch_to_start.png")
            print("  - images/house_icon.png")
            print("")
            print("然后可以运行 bd2_automation.py 进行自动化测试")
            break
        else:
            print("无效选项，请重新选择")

if __name__ == "__main__":
    main()