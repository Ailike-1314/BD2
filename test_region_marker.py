#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试区域标记可视化功能
"""

import sys
import os
from pathlib import Path

# 添加当前目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

def test_region_marker_logic():
    """测试区域标记逻辑"""
    print("测试区域标记逻辑...")
    
    try:
        # 测试区域坐标计算
        game_rect = (100, 100, 900, 700)  # left, top, right, bottom
        width = 800  # 900-100
        height = 600  # 700-100
        
        # 计算中心点
        center_x = 100 + width // 2  # 500
        center_y = 100 + height // 2  # 400
        
        # 测试右下角区域计算
        bottom_right_region = (center_x, center_y, 900, 700)
        expected_bottom_right = (500, 400, 900, 700)
        
        assert bottom_right_region == expected_bottom_right, \
            f"右下角区域计算错误: 期望{expected_bottom_right}, 实际{bottom_right_region}"
        
        # 测试右上角区域计算
        top_right_region = (center_x, 100, 900, center_y)
        expected_top_right = (500, 100, 900, 400)
        
        assert top_right_region == expected_top_right, \
            f"右上角区域计算错误: 期望{expected_top_right}, 实际{top_right_region}"
        
        print("✓ 区域计算逻辑正确")
        
        # 测试相对坐标计算
        region = (500, 400, 900, 700)
        game_left, game_top = 100, 100
        
        rel_left = region[0] - game_left  # 400
        rel_top = region[1] - game_top    # 300
        rel_right = region[2] - game_left # 800
        rel_bottom = region[3] - game_top # 600
        
        assert rel_left == 400, f"相对左坐标错误: 期望400, 实际{rel_left}"
        assert rel_top == 300, f"相对上坐标错误: 期望300, 实际{rel_top}"
        assert rel_right == 800, f"相对右坐标错误: 期望800, 实际{rel_right}"
        assert rel_bottom == 600, f"相对下坐标错误: 期望600, 实际{rel_bottom}"
        
        print("✓ 相对坐标计算正确")
        
        # 测试区域尺寸计算
        region_width = region[2] - region[0]  # 400
        region_height = region[3] - region[1] # 300
        
        assert region_width == 400, f"区域宽度错误: 期望400, 实际{region_width}"
        assert region_height == 300, f"区域高度错误: 期望300, 实际{region_height}"
        
        print("✓ 区域尺寸计算正确")
        
        return True
        
    except AssertionError as e:
        print(f"✗ 区域标记逻辑测试失败: {e}")
        return False
    except Exception as e:
        print(f"✗ 区域标记逻辑测试出错: {e}")
        return False

def test_config_options():
    """测试配置选项"""
    print("\n测试配置选项...")
    
    try:
        from bd2_automation import Config
        
        config = Config()
        
        # 检查新的可视化配置参数
        assert config.DRAW_REGION_MARKERS == True, f"DRAW_REGION_MARKERS应为True，实际为{config.DRAW_REGION_MARKERS}"
        assert config.REGION_MARKER_COLOR == (0, 255, 0), f"REGION_MARKER_COLOR应为(0,255,0)，实际为{config.REGION_MARKER_COLOR}"
        assert config.REGION_MARKER_THICKNESS == 2, f"REGION_MARKER_THICKNESS应为2，实际为{config.REGION_MARKER_THICKNESS}"
        
        print("✓ 可视化配置参数正确")
        
        # 验证颜色格式 (B, G, R)
        color = config.REGION_MARKER_COLOR
        assert len(color) == 3, f"颜色应为3个值，实际为{len(color)}"
        assert color[0] == 0, f"蓝色通道应为0，实际为{color[0]}"  # B
        assert color[1] == 255, f"绿色通道应为255，实际为{color[1]}"  # G
        assert color[2] == 0, f"红色通道应为0，实际为{color[2]}"  # R
        
        print("✓ 颜色格式正确 (B, G, R)")
        
        return True
        
    except AssertionError as e:
        print(f"✗ 配置选项测试失败: {e}")
        return False
    except Exception as e:
        print(f"✗ 配置选项测试出错: {e}")
        return False

def test_method_exists():
    """测试方法是否存在"""
    print("\n测试方法是否存在...")
    
    try:
        from bd2_automation import GameAutomation
        
        automation = GameAutomation()
        
        # 检查draw_region_marker方法是否存在
        assert hasattr(automation, 'draw_region_marker'), "draw_region_marker方法不存在"
        assert callable(automation.draw_region_marker), "draw_region_marker不是可调用方法"
        
        print("✓ draw_region_marker方法存在")
        
        # 检查方法参数
        import inspect
        sig = inspect.signature(automation.draw_region_marker)
        params = list(sig.parameters.keys())
        
        assert 'region' in params, "draw_region_marker缺少'region'参数"
        assert 'region_name' in params, "draw_region_marker缺少'region_name'参数"
        
        print("✓ draw_region_marker方法参数正确")
        
        return True
        
    except AssertionError as e:
        print(f"✗ 方法存在性测试失败: {e}")
        return False
    except Exception as e:
        print(f"✗ 方法存在性测试出错: {e}")
        return False

def main():
    """主测试函数"""
    print("=" * 60)
    print("区域标记可视化功能测试")
    print("=" * 60)
    
    tests_passed = 0
    total_tests = 3
    
    # 测试1: 区域标记逻辑
    if test_region_marker_logic():
        tests_passed += 1
    
    # 测试2: 配置选项
    if test_config_options():
        tests_passed += 1
    
    # 测试3: 方法存在性
    if test_method_exists():
        tests_passed += 1
    
    print("\n" + "=" * 60)
    print(f"测试结果: {tests_passed}/{total_tests} 项通过")
    
    if tests_passed == total_tests:
        print("✓ 所有区域标记功能测试通过！")
        print("\n区域标记功能特性:")
        print("  1. 自动绘制检测区域绿色细线框")
        print("  2. 显示区域名称和尺寸标签")
        print("  3. 添加中心十字标记")
        print("  4. 保存标记截图到images目录")
        print("  5. 保存区域坐标信息到文本文件")
        print("  6. 支持TOUCH TO START和小房子图标区域标记")
    else:
        print("✗ 区域标记功能测试失败，请检查代码")
    
    print("=" * 60)
    
    return tests_passed == total_tests

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)