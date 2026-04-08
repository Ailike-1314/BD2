#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
棕色尘埃II (BrownDust II) 自动化游戏脚本
使用PrintWindow API进行窗口截图，避免窗口遮挡问题
"""

import os
import sys
import time
import subprocess
from pathlib import Path
from ctypes import windll, Structure, sizeof, byref, c_int, POINTER, c_ubyte
from ctypes.wintypes import HWND, RECT, UINT, DWORD, WORD

import cv2
import numpy as np
import win32gui
import win32con
import win32process
import win32api
import ctypes
from PIL import Image
import mss

# Windows API structures
class BITMAPINFOHEADER(Structure):
    _fields_ = [
        ('biSize', DWORD),
        ('biWidth', DWORD),
        ('biHeight', DWORD),
        ('biPlanes', WORD),
        ('biBitCount', WORD),
        ('biCompression', DWORD),
        ('biSizeImage', DWORD),
        ('biXPelsPerMeter', DWORD),
        ('biYPelsPerMeter', DWORD),
        ('biClrUsed', DWORD),
        ('biClrImportant', DWORD)
    ]

# 临时文件目录
TMP_DIR = Path(__file__).parent / "tmp"
TMP_DIR.mkdir(exist_ok=True)

# Windows API 常量
PW_RENDERFULLCONTENT = 2  # Windows 8.1+ 支持，捕获整个窗口内容包括被遮挡部分

# 配置参数
class Config:
    GAME_EXE_PATH = r"E:\Neowiz\Browndust2\Browndust2_10000001\BrownDust II.exe"
    IMAGES_DIR = Path(__file__).parent / "images"
    
    # 超时和重试设置
    LAUNCH_TIMEOUT = 180
    RETRY_COUNT = 10
    RETRY_INTERVAL = 5
    
    # 图像匹配阈值
    MATCH_THRESHOLD = 0.4
    
    # 游戏启动后等待时间
    GAME_LAUNCH_WAIT = 5
    
    # 调试设置
    DEBUG_SAVE = True

class GameAutomation:
    def __init__(self, config=None):
        self.config = config or Config()
        self.game_hwnd = None
        self.game_pid = None
        self.game_rect = None
        self.debug_count = 0
        
        self.config.IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    
    def log(self, message, level="INFO"):
        """日志输出"""
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] [{level}] {message}")
    
    def get_window_rect(self):
        """获取窗口矩形"""
        if not self.game_hwnd:
            return None
        try:
            return win32gui.GetWindowRect(self.game_hwnd)
        except:
            return None
    
    def capture_window_by_handle(self):
        """
        使用PrintWindow API截取游戏窗口
        即使窗口被遮挡也能正确截取内容
        """
        if not self.game_hwnd:
            return None
        
        try:
            # 获取窗口位置和大小
            left, top, right, bottom = win32gui.GetWindowRect(self.game_hwnd)
            width = right - left
            height = bottom - top
            
            if width <= 0 or height <= 0:
                self.log(f"窗口尺寸无效: {width}x{height}", "ERROR")
                return None
            
            hwnd = self.game_hwnd
            
            # 使用windll直接调用Windows API
            user32 = windll.user32
            gdi32 = windll.gdi32
            
            # 获取窗口设备上下文
            hwndDC = user32.GetDC(hwnd)
            memDC = gdi32.CreateCompatibleDC(hwndDC)
            
            # 创建位图
            saveBitMap = gdi32.CreateCompatibleBitmap(hwndDC, width, height)
            gdi32.SelectObject(memDC, saveBitMap)
            
            # 尝试使用PrintWindow
            result = user32.PrintWindow(hwnd, memDC, 0)
            if result == 0:
                # 如果PrintWindow失败，使用BitBlt
                gdi32.BitBlt(memDC, 0, 0, width, height, hwndDC, 0, 0, 0x00CC0020)  # SRCCOPY
            
            # 使用GetDIBits获取位图数据
            bmi = BITMAPINFOHEADER()
            bmi.biSize = sizeof(BITMAPINFOHEADER)
            bmi.biWidth = width
            bmi.biHeight = -height  # 负值表示自上而下
            bmi.biPlanes = 1
            bmi.biBitCount = 32
            bmi.biCompression = 0  # BI_RGB
            
            # 分配内存
            img_array = np.zeros((height, width, 4), dtype=np.uint8)
            lines = gdi32.GetDIBits(
                memDC, saveBitMap, 0, height,
                img_array.ctypes.data_as(POINTER(c_ubyte)),
                byref(bmi), 0
            )
            
            if lines == 0:
                self.log("GetDIBits失败", "ERROR")
                gdi32.DeleteObject(saveBitMap)
                gdi32.DeleteDC(memDC)
                user32.ReleaseDC(hwnd, hwndDC)
                return None
            
            # BGRA转BGR
            screenshot_cv = cv2.cvtColor(img_array, cv2.COLOR_BGRA2BGR)
            
            # 清理资源
            gdi32.DeleteObject(saveBitMap)
            gdi32.DeleteDC(memDC)
            user32.ReleaseDC(hwnd, hwndDC)
            
            # 保存窗口位置
            self.game_rect = (left, top, right, bottom)
            
            return screenshot_cv
                
        except Exception as e:
            self.log(f"窗口截图失败: {e}", "ERROR")
            import traceback
            traceback.print_exc()
            return None
    
    def activate_game_window(self):
        """激活游戏窗口并确保在最前面"""
        if not self.game_hwnd:
            return False
        
        try:
            # 如果窗口最小化，恢复
            if win32gui.IsIconic(self.game_hwnd):
                win32gui.ShowWindow(self.game_hwnd, win32con.SW_RESTORE)
                time.sleep(0.3)
            
            # 将窗口放到最前面
            win32gui.BringWindowToTop(self.game_hwnd)
            win32gui.SetForegroundWindow(self.game_hwnd)
            
            # 使用SetWindowPos确保窗口在最前
            win32gui.SetWindowPos(
                self.game_hwnd,
                win32con.HWND_TOPMOST,
                0, 0, 0, 0,
                win32con.SWP_NOMOVE | win32con.SWP_NOSIZE
            )
            
            # 短暂延迟后恢复正常Z顺序（但保持可见）
            time.sleep(0.1)
            win32gui.SetWindowPos(
                self.game_hwnd,
                win32con.HWND_NOTOPMOST,
                0, 0, 0, 0,
                win32con.SWP_NOMOVE | win32con.SWP_NOSIZE
            )
            
            return True
            
        except Exception as e:
            self.log(f"激活游戏窗口失败: {e}", "ERROR")
            return False
    
    def send_click_to_window(self, x, y):
        """
        使用Windows消息发送点击到游戏窗口
        """
        if not self.game_hwnd:
            return False
        
        try:
            # 获取窗口客户区坐标
            client_x, client_y = win32gui.ScreenToClient(self.game_hwnd, (int(x), int(y)))
            
            # 构造lParam
            lParam = win32api.MAKELONG(client_x, client_y)
            
            # 激活窗口
            self.activate_game_window()
            time.sleep(0.1)
            
            # 发送鼠标按下消息
            win32gui.PostMessage(self.game_hwnd, win32con.WM_LBUTTONDOWN, win32con.MK_LBUTTON, lParam)
            time.sleep(0.05)
            
            # 发送鼠标释放消息
            win32gui.PostMessage(self.game_hwnd, win32con.WM_LBUTTONUP, 0, lParam)
            
            self.log(f"点击位置(屏幕坐标): ({int(x)}, {int(y)})")
            return True
            
        except Exception as e:
            self.log(f"发送点击消息失败: {e}", "ERROR")
            return False
    
    def find_game_window(self, window_title="BrownDust II"):
        """查找游戏窗口句柄"""
        try:
            def enum_windows_callback(hwnd, results):
                if win32gui.IsWindowVisible(hwnd):
                    title = win32gui.GetWindowText(hwnd)
                    if window_title.lower() in title.lower():
                        results.append(hwnd)
            
            windows = []
            win32gui.EnumWindows(enum_windows_callback, windows)
            
            if windows:
                hwnd = windows[0]
                left, top, right, bottom = win32gui.GetWindowRect(hwnd)
                rect = (left, top, right, bottom)
                _, pid = win32process.GetWindowThreadProcessId(hwnd)
                
                self.log(f"找到游戏窗口: 句柄={hwnd}, PID={pid}, 位置={rect}")
                return hwnd, rect, pid
            
            self.log(f"未找到标题包含 '{window_title}' 的窗口", "WARNING")
            return None, None, None
            
        except Exception as e:
            self.log(f"查找游戏窗口时出错: {e}", "ERROR")
            return None, None, None
    
    def launch_game(self):
        """启动游戏"""
        self.log(f"启动游戏: {self.config.GAME_EXE_PATH}")
        
        if not os.path.exists(self.config.GAME_EXE_PATH):
            self.log(f"游戏执行文件不存在: {self.config.GAME_EXE_PATH}", "ERROR")
            return False
        
        try:
            process = subprocess.Popen(
                [self.config.GAME_EXE_PATH],
                shell=True,
                creationflags=subprocess.CREATE_NEW_CONSOLE
            )
            self.game_pid = process.pid
            self.log(f"游戏启动成功，PID: {self.game_pid}")
            
            start_time = time.time()
            while time.time() - start_time < self.config.LAUNCH_TIMEOUT:
                hwnd, rect, pid = self.find_game_window()
                if hwnd:
                    self.game_hwnd = hwnd
                    self.game_rect = rect
                    self.log(f"游戏窗口已出现，句柄: {hwnd}")
                    return True
                time.sleep(2)
            
            self.log(f"游戏启动超时({self.config.LAUNCH_TIMEOUT}秒)", "ERROR")
            return False
            
        except Exception as e:
            self.log(f"启动游戏时出错: {e}", "ERROR")
            return False
    
    def find_image_on_window(self, template_path, region=None, threshold=None):
        """
        在游戏窗口中查找模板图片
        """
        if threshold is None:
            threshold = self.config.MATCH_THRESHOLD
        
        try:
            if not os.path.exists(template_path):
                self.log(f"模板图片不存在: {template_path}", "WARNING")
                return None, None, 0
            
            template = cv2.imread(template_path, cv2.IMREAD_UNCHANGED)
            if template is None:
                self.log(f"无法加载模板图片: {template_path}", "WARNING")
                return None, None, 0
            
            # 使用PrintWindow截取游戏窗口
            screenshot_cv = self.capture_window_by_handle()
            if screenshot_cv is None:
                self.log("无法截取游戏窗口", "ERROR")
                return None, None, 0
            
            # 如果指定了区域，在区域内搜索
            if region:
                left, top, right, bottom = region
                window_left, window_top, _, _ = self.game_rect
                rel_left = left - window_left
                rel_top = top - window_top
                rel_right = right - window_left
                rel_bottom = bottom - window_top
                
                # 确保区域在截图范围内
                h, w = screenshot_cv.shape[:2]
                rel_left = max(0, min(rel_left, w))
                rel_top = max(0, min(rel_top, h))
                rel_right = max(0, min(rel_right, w))
                rel_bottom = max(0, min(rel_bottom, h))
                
                if rel_bottom > rel_top and rel_right > rel_left:
                    screenshot_cv = screenshot_cv[rel_top:rel_bottom, rel_left:rel_right]
                else:
                    self.log("搜索区域无效", "WARNING")
                    return None, None, 0
            
            # 模板匹配
            result = cv2.matchTemplate(screenshot_cv, template, cv2.TM_CCOEFF_NORMED)
            min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
            
            if max_val >= threshold:
                th, tw = template.shape[:2]
                center_x = max_loc[0] + tw // 2
                center_y = max_loc[1] + th // 2
                
                # 转换为屏幕坐标
                if region:
                    screen_x = left + center_x
                    screen_y = top + center_y
                else:
                    screen_x = self.game_rect[0] + center_x
                    screen_y = self.game_rect[1] + center_y
                
                self.log(f"找到匹配! 位置: ({screen_x}, {screen_y}), 匹配度: {max_val:.3f}")
                return screen_x, screen_y, max_val
            
            return None, None, max_val
                
        except Exception as e:
            self.log(f"图像匹配时出错: {e}", "ERROR")
            import traceback
            traceback.print_exc()
            return None, None, 0
    
    def show_failure_popup(self, title="任务失败", message="未能找到并点击TOUCH TO START按钮"):
        """显示失败弹窗"""
        try:
            ctypes.windll.user32.MessageBoxW(0, message, title, 0x10)
        except:
            print(f"\n{'='*60}")
            print(f"任务失败: {message}")
            print(f"{'='*60}\n")
    
    def calculate_bottom_right_region(self):
        """计算窗口右下角四分之一区域"""
        if not self.game_rect:
            return None
        
        window_left, window_top, window_right, window_bottom = self.game_rect
        window_width = window_right - window_left
        window_height = window_bottom - window_top
        
        center_x = window_left + window_width // 2
        center_y = window_top + window_height // 2
        
        # 右下角四分之一区域
        region = (center_x, center_y, window_right, window_bottom)
        
        self.log(f"窗口尺寸: {window_width}x{window_height}")
        self.log(f"窗口中心点: ({center_x}, {center_y})")
        self.log(f"搜索区域(右下角): {region}")
        
        return region
    
    def is_game_window_active(self):
        """检查游戏窗口是否仍然存在"""
        if not self.game_hwnd:
            return False
        try:
            return win32gui.IsWindowVisible(self.game_hwnd)
        except:
            return False
    
    def refresh_window_rect(self):
        """刷新窗口位置"""
        if self.game_hwnd:
            try:
                left, top, right, bottom = win32gui.GetWindowRect(self.game_hwnd)
                self.game_rect = (left, top, right, bottom)
                return True
            except:
                return False
        return False
    
    def save_debug_screenshot(self, screenshot_cv=None):
        """保存调试截图"""
        if not self.config.DEBUG_SAVE:
            return
        
        try:
            self.debug_count += 1
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            
            if screenshot_cv is not None:
                cv2.imwrite(str(TMP_DIR / f"debug_{self.debug_count}_{timestamp}_window.png"), screenshot_cv)
            else:
                screenshot = self.capture_window_by_handle()
                if screenshot is not None:
                    cv2.imwrite(str(TMP_DIR / f"debug_{self.debug_count}_{timestamp}_window.png"), screenshot)
                
            self.log(f"调试截图已保存: debug_{self.debug_count}_{timestamp}_window.png")
            
        except Exception as e:
            self.log(f"保存调试截图失败: {e}", "WARNING")
    
    def find_and_click_touch_to_start(self):
        """查找并点击TOUCH TO START按钮"""
        template_path = self.config.IMAGES_DIR / "touch_to_start.png"
        
        if not template_path.exists():
            self.log(f"TOUCH TO START模板图片不存在: {template_path}", "ERROR")
            return False
        
        # 重试10次
        for i in range(self.config.RETRY_COUNT):
            # 检查游戏窗口是否还存在
            if not self.is_game_window_active():
                self.log(f"游戏窗口已关闭，任务终止", "ERROR")
                self.show_failure_popup("游戏关闭", "游戏窗口已关闭")
                return False
            
            # 刷新窗口位置
            self.refresh_window_rect()
            
            # 计算右下角四分之一区域
            region = self.calculate_bottom_right_region()
            if not region:
                self.log("无法获取游戏窗口区域", "ERROR")
                return False
            
            self.log(f"尝试 {i+1}/{self.config.RETRY_COUNT}")
            
            # 保存调试截图
            self.save_debug_screenshot()
            
            x, y, confidence = self.find_image_on_window(
                str(template_path), 
                region=region
            )
            
            if x and y:
                # 使用Windows消息发送点击
                if self.send_click_to_window(int(x), int(y)):
                    self.log("成功点击TOUCH TO START按钮")
                    return True
                else:
                    self.log("点击失败", "WARNING")
            else:
                self.log(f"未找到匹配，最高匹配度: {confidence:.3f}")
            
            if i < self.config.RETRY_COUNT - 1:
                self.log(f"等待{self.config.RETRY_INTERVAL}秒后重试...")
                time.sleep(self.config.RETRY_INTERVAL)
        
        return False
    
    def run(self):
        """执行自动化任务"""
        self.log("=== 开始执行任务 ===")
        
        # 步骤1: 启动游戏
        self.log("步骤1: 启动游戏")
        if not self.launch_game():
            self.show_failure_popup("启动失败", "无法启动游戏，请检查游戏路径是否正确")
            return False
        
        # 等待游戏加载
        self.log(f"等待游戏加载 {self.config.GAME_LAUNCH_WAIT}秒...")
        time.sleep(self.config.GAME_LAUNCH_WAIT)
        
        # 步骤2: 查找并点击TOUCH TO START
        self.log("步骤2: 查找并点击TOUCH TO START")
        if not self.find_and_click_touch_to_start():
            self.show_failure_popup("任务失败", f"在{self.config.RETRY_COUNT}次尝试后未能找到TOUCH TO START按钮\n\n调试截图已保存到 tmp 文件夹")
            return False
        
        self.log("任务完成!")
        return True

def main():
    """主函数"""
    print("=" * 60)
    print("棕色尘埃II (BrownDust II) 自动化脚本")
    print("=" * 60)
    
    automation = GameAutomation()
    
    try:
        success = automation.run()
        
        if success:
            print("\n" + "=" * 60)
            print("任务执行成功!")
            print("=" * 60)
            return 0
        else:
            return 1
            
    except KeyboardInterrupt:
        print("\n\n用户中断，退出程序。")
        return 130
    except Exception as e:
        print(f"\n\n程序出错: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())