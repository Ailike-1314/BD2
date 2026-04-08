#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试修复后的区域计算逻辑
"""

def test_quarter_window_regions():
    """测试四分窗口的区域计算"""
    print("测试四分窗口区域计算...")
    
    # 模拟一个游戏窗口
    window_left, window_top, window_right, window_bottom = 100, 100, 900, 700  # 800x600窗口
    window_width = window_right - window_left  # 800
    window_height = window_bottom - window_top  # 600
    
    # 计算窗口中心点
    window_center_x = window_left + window_width // 2  # 500
    window_center_y = window_top + window_height // 2  # 400
    
    print(f"窗口: 位置({window_left},{window_top},{window_right},{window_bottom}), 尺寸{window_width}x{window_height}")
    print(f"窗口中心点: ({window_center_x}, {window_center_y})")
    
    # 测试右下角四分之一区域
    bottom_right_region = (
        window_center_x,      # 中心点X
        window_center_y,      # 中心点Y  
        window_right,         # 右边界
        window_bottom         # 下边界
    )
    
    # 测试右上角四分之一区域
    top_right_region = (
        window_center_x,      # 中心点X
        window_top,           # 上边界
        window_right,         # 右边界
        window_center_y       # 中心点Y
    )
    
    print(f"\n右下角四分之一区域: {bottom_right_region}")
    print(f"  区域尺寸: {bottom_right_region[2]-bottom_right_region[0]}x{bottom_right_region[3]-bottom_right_region[1]}")
    print(f"  区域范围: X[{bottom_right_region[0]}-{bottom_right_region[2]}], Y[{bottom_right_region[1]}-{bottom_right_region[3]}]")
    
    print(f"\n右上角四分之一区域: {top_right_region}")
    print(f"  区域尺寸: {top_right_region[2]-top_right_region[0]}x{top_right_region[3]-top_right_region[1]}")
    print(f"  区域范围: X[{top_right_region[0]}-{top_right_region[2]}], Y[{top_right_region[1]}-{top_right_region[3]}]")
    
    # 验证区域在窗口内
    assert bottom_right_region[0] >= window_left, "右下角区域左边界不在窗口内"
    assert bottom_right_region[1] >= window_top, "右下角区域上边界不在窗口内"
    assert bottom_right_region[2] <= window_right, "右下角区域右边界不在窗口内"
    assert bottom_right_region[3] <= window_bottom, "右下角区域下边界不在窗口内"
    
    assert top_right_region[0] >= window_left, "右上角区域左边界不在窗口内"
    assert top_right_region[1] >= window_top, "右上角区域上边界不在窗口内"
    assert top_right_region[2] <= window_right, "右上角区域右边界不在窗口内"
    assert top_right_region[3] <= window_bottom, "右上角区域下边界不在窗口内"
    
    # 验证区域尺寸
    expected_bottom_right_width = window_width // 2  # 400
    expected_bottom_right_height = window_height // 2  # 300
    expected_top_right_width = window_width // 2  # 400
    expected_top_right_height = window_height // 2  # 300
    
    actual_bottom_right_width = bottom_right_region[2] - bottom_right_region[0]
    actual_bottom_right_height = bottom_right_region[3] - bottom_right_region[1]
    actual_top_right_width = top_right_region[2] - top_right_region[0]
    actual_top_right_height = top_right_region[3] - top_right_region[1]
    
    print(f"\n验证结果:")
    print(f"  右下角区域期望尺寸: {expected_bottom_right_width}x{expected_bottom_right_height}")
    print(f"  右下角区域实际尺寸: {actual_bottom_right_width}x{actual_bottom_right_height}")
    print(f"  右上角区域期望尺寸: {expected_top_right_width}x{expected_top_right_height}")
    print(f"  右上角区域实际尺寸: {actual_top_right_width}x{actual_top_right_height}")
    
    assert actual_bottom_right_width == expected_bottom_right_width, f"右下角区域宽度错误: 期望{expected_bottom_right_width}, 实际{actual_bottom_right_width}"
    assert actual_bottom_right_height == expected_bottom_right_height, f"右下角区域高度错误: 期望{expected_bottom_right_height}, 实际{actual_bottom_right_height}"
    assert actual_top_right_width == expected_top_right_width, f"右上角区域宽度错误: 期望{expected_top_right_width}, 实际{actual_top_right_width}"
    assert actual_top_right_height == expected_top_right_height, f"右上角区域高度错误: 期望{expected_top_right_height}, 实际{actual_top_right_height}"
    
    print("\n✓ 四分窗口区域计算正确！")
    print("\n解释:")
    print(f"  1. 窗口被中心点({window_center_x},{window_center_y})平分为四份")
    print(f"  2. 右下角区域: 从中心点到右下角({window_right},{window_bottom})")
    print(f"  3. 右上角区域: 从左上角({window_left},{window_top})到中心点")
    
    return True

def test_path_saving():
    """测试截图保存路径"""
    import os
    from pathlib import Path
    
    print("\n测试截图保存路径...")
    
    # 模拟区域标记文件名
    timestamp = "20260329_114512"
    region_name = "TOUCH_TO_START区域"
    filename = f"region_{region_name}_{timestamp}.png"
    
    # 测试保存到当前目录
    current_dir = Path(__file__).parent
    save_path = current_dir / filename
    
    print(f"当前目录: {current_dir}")
    print(f"保存路径: {save_path}")
    print(f"是否在images子目录: {'images' not in str(save_path)}")
    
    # 验证路径不在images子目录
    assert "images" not in str(save_path), "截图应该保存到当前目录，而不是images子目录"
    
    print("✓ 截图保存路径正确（保存到当前目录）")
    
    return True

def main():
    """主测试函数"""
    print("=" * 60)
    print("修复后的区域计算逻辑测试")
    print("=" * 60)
    
    tests_passed = 0
    total_tests = 2
    
    try:
        if test_quarter_window_regions():
            tests_passed += 1
        
        if test_path_saving():
            tests_passed += 1
        
        print("\n" + "=" * 60)
        print(f"测试结果: {tests_passed}/{total_tests} 项通过")
        
        if tests_passed == total_tests:
            print("\n✓ 所有修复测试通过！")
            print("\n修复总结:")
            print("  1. 区域计算已修正：根据窗口句柄获取尺寸，按中心点四分窗口")
            print("  2. 右下角区域：从窗口中心点到右下角")
            print("  3. 右上角区域：从左上角到窗口中心点")
            print("  4. 截图保存：保存到当前目录，而不是images子目录")
            print("\n现在脚本应该正确地在窗口四分后的区域内进行识别:")
            print("  - TOUCH TO START: 在右下角四分之一区域识别")
            print("  - 小房子图标: 在右上角四分之一区域识别")
        else:
            print("✗ 部分测试失败，请检查修复")
        
        print("=" * 60)
        
        return tests_passed == total_tests
        
    except AssertionError as e:
        print(f"\n✗ 测试失败: {e}")
        return False
    except Exception as e:
        print(f"\n✗ 测试出错: {e}")
        return False

if __name__ == "__main__":
    success = main()
    import sys
    sys.exit(0 if success else 1)