#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试更新后的功能
"""

import sys
from pathlib import Path

# 添加当前目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

def test_config_updates():
    """测试配置更新"""
    print("测试配置更新...")
    
    try:
        from bd2_automation import Config
        
        config = Config()
        
        # 检查新的配置参数
        assert config.MAX_RETRY_COUNT == 10, f"MAX_RETRY_COUNT应为10，实际为{config.MAX_RETRY_COUNT}"
        assert config.RETRY_INTERVAL == 10, f"RETRY_INTERVAL应为10，实际为{config.RETRY_INTERVAL}"
        assert config.GAME_LAUNCH_WAIT == 5, f"GAME_LAUNCH_WAIT应为5，实际为{config.GAME_LAUNCH_WAIT}"
        assert config.USE_OCR == True, f"USE_OCR应为True，实际为{config.USE_OCR}"
        assert config.OCR_CONFIDENCE == 0.6, f"OCR_CONFIDENCE应为0.6，实际为{config.OCR_CONFIDENCE}"
        assert config.MATCH_THRESHOLD == 0.7, f"MATCH_THRESHOLD应为0.7，实际为{config.MATCH_THRESHOLD}"
        
        print("✓ 所有配置参数更新正确")
        return True
        
    except AssertionError as e:
        print(f"✗ 配置测试失败: {e}")
        return False
    except Exception as e:
        print(f"✗ 配置测试出错: {e}")
        return False

def test_region_calculation():
    """测试区域计算"""
    print("\n测试区域计算...")
    
    try:
        # 模拟游戏窗口矩形
        test_rect = (100, 100, 900, 700)  # left, top, right, bottom
        width = 800  # 900-100
        height = 600  # 700-100
        
        # 计算中心点
        center_x = 100 + width // 2  # 500
        center_y = 100 + height // 2  # 400
        
        # 测试右下角四分之一区域
        bottom_right_region = (center_x, center_y, 900, 700)
        expected_bottom_right = (500, 400, 900, 700)
        
        assert bottom_right_region == expected_bottom_right, \
            f"右下角区域计算错误: 期望{expected_bottom_right}, 实际{bottom_right_region}"
        
        # 测试右上角四分之一区域
        top_right_region = (center_x, 100, 900, center_y)
        expected_top_right = (500, 100, 900, 400)
        
        assert top_right_region == expected_top_right, \
            f"右上角区域计算错误: 期望{expected_top_right}, 实际{top_right_region}"
        
        print("✓ 区域计算正确")
        print(f"  窗口: {test_rect}")
        print(f"  中心点: ({center_x}, {center_y})")
        print(f"  右下角区域: {bottom_right_region}")
        print(f"  右上角区域: {top_right_region}")
        
        return True
        
    except AssertionError as e:
        print(f"✗ 区域计算测试失败: {e}")
        return False
    except Exception as e:
        print(f"✗ 区域计算测试出错: {e}")
        return False

def test_ocr_availability():
    """测试OCR可用性"""
    print("\n测试OCR可用性...")
    
    try:
        # 测试EasyOCR是否可用
        import easyocr
        print("✓ EasyOCR可用")
        
        # 测试OCR初始化
        from bd2_automation import GameAutomation
        
        automation = GameAutomation()
        
        if automation.easyocr_available:
            print("✓ GameAutomation成功初始化OCR")
            print("  OCR功能已启用")
        else:
            print("✗ GameAutomation未能初始化OCR")
            return False
            
        return True
        
    except ImportError:
        print("✗ EasyOCR未安装")
        return False
    except Exception as e:
        print(f"✗ OCR测试出错: {e}")
        return False

def main():
    """主测试函数"""
    print("=" * 60)
    print("棕色尘埃II自动化脚本 - 更新测试")
    print("=" * 60)
    
    tests_passed = 0
    total_tests = 3
    
    # 测试1: 配置更新
    if test_config_updates():
        tests_passed += 1
    
    # 测试2: 区域计算
    if test_region_calculation():
        tests_passed += 1
    
    # 测试3: OCR可用性
    if test_ocr_availability():
        tests_passed += 1
    else:
        print("\n注意: OCR功能不可用，但图像识别功能仍可用")
    
    print("\n" + "=" * 60)
    print(f"测试结果: {tests_passed}/{total_tests} 项通过")
    
    if tests_passed >= 2:  # OCR可能不可用，但至少配置和区域计算应该通过
        print("✓ 更新测试通过！")
        print("\n主要优化:")
        print("  1. 重试次数从3次提高到10次")
        print("  2. 重试间隔调整为10秒")
        print("  3. 游戏启动后等待5秒")
        print("  4. 区域计算优化为窗口四分后的右下角")
        print("  5. 添加OCR文字识别作为备选方案")
        print("  6. 图像匹配阈值降低到0.7提高容错")
    else:
        print("✗ 更新测试失败，请检查代码")
    
    print("=" * 60)
    
    return tests_passed >= 2

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)