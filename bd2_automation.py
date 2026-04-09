#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
棕色尘埃II (BrownDust II) 自动化游戏脚本
- 使用Windows消息进行后台操作，不干扰前台工作
- 使用图像匹配检测TOUCH TO START
"""

import os
import sys
import time
import subprocess
from pathlib import Path
import numpy as np
import cv2
import win32gui
import win32con
import win32process
import win32api
import ctypes

# 临时文件目录
TMP_DIR = Path(__file__).parent / "tmp"
TMP_DIR.mkdir(exist_ok=True)

# 配置参数
class Config:
    GAME_EXE_PATH = r"E:\Neowiz\Browndust2\Browndust2_10000001\BrownDust II.exe"
    GAME_WINDOW_TITLE = "BrownDust II"
    IMAGES_DIR = Path(__file__).parent / "images"
    
    # 超时和重试设置
    LAUNCH_TIMEOUT = 180
    RETRY_COUNT = 20
    RETRY_INTERVAL = 3
    
    # 图像匹配阈值
    MATCH_THRESHOLD = 0.7
    
    # 游戏启动后等待时间
    GAME_LAUNCH_WAIT = 5
    
    # 调试设置
    DEBUG_SAVE = True


# ==================== 工具类 ====================

class ImageFinder:
    """图像匹配工具类"""
    
    def __init__(self, template_path, threshold=0.7):
        """
        初始化图像匹配器
        template_path: 模板图片路径
        threshold: 匹配阈值 (0-1)
        """
        self.template_path = template_path
        self.threshold = threshold
        self.template = None
        self.template_size = None
        self._load_template()
    
    def _load_template(self):
        """加载模板图片"""
        if not os.path.exists(self.template_path):
            print(f"[ImageFinder] 模板图片不存在: {self.template_path}")
            return False
        
        self.template = cv2.imread(self.template_path, cv2.IMREAD_COLOR)
        if self.template is None:
            print(f"[ImageFinder] 无法加载模板图片: {self.template_path}")
            return False
        
        self.template_size = (self.template.shape[1], self.template.shape[0])
        print(f"[ImageFinder] 已加载模板: {self.template_path} ({self.template_size[0]}x{self.template_size[1]})")
        return True
    
    def find(self, image, region=None):
        """
        在图像中查找模板
        image: numpy数组 (BGR格式)
        region: 搜索区域 (left, top, right, bottom)，窗口内坐标
        返回: (x, y, confidence) 或 None
        """
        if self.template is None:
            return None
        
        try:
            img_h, img_w = image.shape[:2]
            
            # 确定搜索区域
            if region:
                left, top, right, bottom = region
                left = max(0, min(left, img_w))
                top = max(0, min(top, img_h))
                right = max(0, min(right, img_w))
                bottom = max(0, min(bottom, img_h))
                
                if bottom > top and right > left:
                    search_area = image[top:bottom, left:right]
                    offset_x, offset_y = left, top
                else:
                    search_area = image
                    offset_x, offset_y = 0, 0
            else:
                search_area = image
                offset_x, offset_y = 0, 0
            
            # 确保通道匹配
            if len(search_area.shape) == 2:
                search_area = cv2.cvtColor(search_area, cv2.COLOR_GRAY2BGR)
            elif search_area.shape[2] == 4:
                search_area = cv2.cvtColor(search_area, cv2.COLOR_BGRA2BGR)
            
            # 检查尺寸
            search_h, search_w = search_area.shape[:2]
            if search_h < self.template.shape[0] or search_w < self.template.shape[1]:
                return None
            
            # 模板匹配
            result = cv2.matchTemplate(search_area, self.template, cv2.TM_CCOEFF_NORMED)
            min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
            
            if max_val >= self.threshold:
                tw, th = self.template_size
                center_x = max_loc[0] + tw // 2 + offset_x
                center_y = max_loc[1] + th // 2 + offset_y
                return (center_x, center_y, max_val)
            
            return None
            
        except Exception as e:
            print(f"[ImageFinder] 匹配出错: {e}")
            return None
    
    def exists(self, image, region=None):
        """检查图像中是否存在模板"""
        return self.find(image, region) is not None


class TextFinder:
    """文字识别工具类（EasyOCR）"""
    
    def __init__(self, languages=['en', 'ko']):
        self.languages = languages
        self.reader = None
        self.available = False
        self._initialize()
    
    def _initialize(self):
        """初始化OCR"""
        try:
            import easyocr
            self.reader = easyocr.Reader(
                self.languages,
                gpu=True,
                verbose=False
            )
            self.available = True
            print("[TextFinder] EasyOCR 初始化成功")
        except ImportError:
            print("[TextFinder] EasyOCR 未安装")
            self.available = False
        except Exception as e:
            print(f"[TextFinder] EasyOCR 初始化失败: {e}")
            self.available = False
    
    def find(self, image, target_texts, region=None):
        """
        在图像中查找指定文字
        image: numpy数组 (BGR格式)
        target_texts: 目标文字列表
        region: 搜索区域 (left, top, right, bottom)
        返回: (center_x, center_y, matched_text, confidence) 或 None
        """
        if not self.available or self.reader is None:
            return None
        
        try:
            # 裁剪区域
            if region:
                left, top, right, bottom = region
                h, w = image.shape[:2]
                left = max(0, min(left, w))
                top = max(0, min(top, h))
                right = max(0, min(right, w))
                bottom = max(0, min(bottom, h))
                
                if bottom > top and right > left:
                    image = image[top:bottom, left:right]
                else:
                    return None
            
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            results = self.reader.readtext(image_rgb)
            
            if not results:
                return None
            
            # 查找目标文字
            for bbox, text, confidence in results:
                text_clean = text.strip().upper()
                
                for target in target_texts:
                    target_clean = target.upper()
                    if target_clean in text_clean or text_clean in target_clean:
                        if len(bbox) >= 4:
                            xs = [p[0] for p in bbox]
                            ys = [p[1] for p in bbox]
                            center_x = sum(xs) / len(xs)
                            center_y = sum(ys) / len(ys)
                            
                            return (center_x, center_y, text, confidence)
            
            return None
            
        except Exception as e:
            print(f"[TextFinder] 识别出错: {e}")
            return None
    
    def exists(self, image, target_texts, region=None):
        """检查图像中是否存在指定文字"""
        return self.find(image, target_texts, region) is not None


class WindowHelper:
    """窗口操作辅助类"""
    
    def __init__(self, hwnd):
        self.hwnd = hwnd
    
    def capture(self):
        """截取窗口画面"""
        if not self.hwnd:
            return None
        
        try:
            user32 = ctypes.windll.user32
            gdi32 = ctypes.windll.gdi32
            
            left, top, right, bottom = win32gui.GetWindowRect(self.hwnd)
            width = right - left
            height = bottom - top
            
            if width <= 0 or height <= 0:
                return None
            
            hwndDC = user32.GetDC(self.hwnd)
            memDC = gdi32.CreateCompatibleDC(hwndDC)
            saveBitMap = gdi32.CreateCompatibleBitmap(hwndDC, width, height)
            gdi32.SelectObject(memDC, saveBitMap)
            
            user32.PrintWindow(self.hwnd, memDC, 2)
            
            class BITMAPINFOHEADER(ctypes.Structure):
                _fields_ = [
                    ('biSize', ctypes.c_uint32),
                    ('biWidth', ctypes.c_int),
                    ('biHeight', ctypes.c_int),
                    ('biPlanes', ctypes.c_short),
                    ('biBitCount', ctypes.c_short),
                    ('biCompression', ctypes.c_uint32),
                    ('biSizeImage', ctypes.c_uint32),
                    ('biXPelsPerMeter', ctypes.c_long),
                    ('biYPelsPerMeter', ctypes.c_long),
                    ('biClrUsed', ctypes.c_uint32),
                    ('biClrImportant', ctypes.c_uint32)
                ]
            
            bmi = BITMAPINFOHEADER()
            bmi.biSize = ctypes.sizeof(BITMAPINFOHEADER)
            bmi.biWidth = width
            bmi.biHeight = -height
            bmi.biPlanes = 1
            bmi.biBitCount = 32
            
            img_array = np.zeros((height, width, 4), dtype=np.uint8)
            gdi32.GetDIBits(
                memDC, saveBitMap, 0, height,
                img_array.ctypes.data_as(ctypes.POINTER(ctypes.c_ubyte)),
                ctypes.byref(bmi), 0
            )
            
            gdi32.DeleteObject(saveBitMap)
            gdi32.DeleteDC(memDC)
            user32.ReleaseDC(self.hwnd, hwndDC)
            
            screenshot = cv2.cvtColor(img_array, cv2.COLOR_BGRA2BGR)
            
            if np.mean(screenshot) < 1:
                return None
            
            return screenshot
            
        except Exception as e:
            print(f"[窗口截图] 失败: {e}")
            return None
    
    def send_click(self, x, y, background=True):
        """发送点击消息"""
        try:
            client_x, client_y = win32gui.ScreenToClient(self.hwnd, (int(x), int(y)))
            lParam = win32api.MAKELONG(client_x, client_y)
            
            if not background:
                if win32gui.IsIconic(self.hwnd):
                    win32gui.ShowWindow(self.hwnd, win32con.SW_RESTORE)
                    time.sleep(0.3)
                win32gui.BringWindowToTop(self.hwnd)
                win32gui.SetForegroundWindow(self.hwnd)
                time.sleep(0.1)
            
            win32gui.PostMessage(self.hwnd, win32con.WM_LBUTTONDOWN, win32con.MK_LBUTTON, lParam)
            time.sleep(0.05)
            win32gui.PostMessage(self.hwnd, win32con.WM_LBUTTONUP, 0, lParam)
            
            mode = "后台" if background else "前台"
            print(f"[{mode}点击] 位置: ({int(x)}, {int(y)})")
            return True
            
        except Exception as e:
            print(f"[点击发送] 失败: {e}")
            return False


# ==================== 主程序 ====================

class GameAutomation:
    def __init__(self, config=None):
        self.config = config or Config()
        self.game_hwnd = None
        self.game_rect = None
        self.window_helper = None
        self.game_was_already_running = False
        
        # 初始化图像识别器
        self.image_finder = None
        self._init_image_finder()
        
        self.config.IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    
    def _init_image_finder(self):
        """初始化图像识别器"""
        template_path = self.config.IMAGES_DIR / "touch_to_start.png"
        if template_path.exists():
            self.image_finder = ImageFinder(
                str(template_path),
                threshold=self.config.MATCH_THRESHOLD
            )
    
    def log(self, message, level="INFO"):
        """日志输出"""
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] [{level}] {message}")
    
    def find_game_window(self):
        """查找游戏窗口"""
        try:
            def enum_callback(hwnd, results):
                if win32gui.IsWindowVisible(hwnd):
                    title = win32gui.GetWindowText(hwnd)
                    if self.config.GAME_WINDOW_TITLE.lower() in title.lower():
                        results.append(hwnd)
            
            windows = []
            win32gui.EnumWindows(enum_callback, windows)
            
            if windows:
                hwnd = windows[0]
                rect = win32gui.GetWindowRect(hwnd)
                self.log(f"找到游戏窗口: 句柄={hwnd}, 位置={rect}")
                return hwnd, rect
            
            return None, None
            
        except Exception as e:
            self.log(f"查找游戏窗口失败: {e}", "ERROR")
            return None, None
    
    def launch_game(self):
        """启动游戏"""
        self.log("检查游戏是否已启动...")
        hwnd, rect = self.find_game_window()
        
        if hwnd:
            self.game_hwnd = hwnd
            self.game_rect = rect
            self.window_helper = WindowHelper(hwnd)
            self.game_was_already_running = True
            self.log("✓ 游戏已在运行")
            return True
        
        self.log(f"启动游戏: {self.config.GAME_EXE_PATH}")
        
        if not os.path.exists(self.config.GAME_EXE_PATH):
            self.log(f"游戏文件不存在: {self.config.GAME_EXE_PATH}", "ERROR")
            return False
        
        try:
            process = subprocess.Popen(
                [self.config.GAME_EXE_PATH],
                shell=True,
                creationflags=subprocess.DETACHED_PROCESS
            )
            
            start_time = time.time()
            while time.time() - start_time < self.config.LAUNCH_TIMEOUT:
                hwnd, rect = self.find_game_window()
                if hwnd:
                    self.game_hwnd = hwnd
                    self.game_rect = rect
                    self.window_helper = WindowHelper(hwnd)
                    self.log(f"游戏已启动，句柄: {hwnd}")
                    return True
                time.sleep(2)
            
            self.log("游戏启动超时", "ERROR")
            return False
            
        except Exception as e:
            self.log(f"启动游戏失败: {e}", "ERROR")
            return False
    
    def get_search_region(self):
        """获取搜索区域（右下角）"""
        if not self.game_rect:
            return None
        
        left, top, right, bottom = self.game_rect
        width = right - left
        height = bottom - top
        
        center_x = width // 2
        center_y = height // 2
        
        return (center_x, center_y, width, height)
    
    def wait_for_touch_to_start(self):
        """等待并点击TOUCH TO START"""
        self.log("=" * 60)
        self.log("开始查找 TOUCH TO START")
        self.log("=" * 60)
        
        if self.image_finder is None:
            self.log("图像识别器未初始化", "ERROR")
            return False
        
        retry_count = self.config.RETRY_COUNT
        retry_interval = self.config.RETRY_INTERVAL
        
        for i in range(retry_count):
            if not win32gui.IsWindowVisible(self.game_hwnd):
                self.log("游戏窗口已关闭", "ERROR")
                return False
            
            # 刷新窗口位置
            try:
                self.game_rect = win32gui.GetWindowRect(self.game_hwnd)
            except:
                pass
            
            region = self.get_search_region()
            if not region:
                continue
            
            self.log(f"\n尝试 {i+1}/{retry_count}")
            
            # 截图
            screenshot = self.window_helper.capture()
            if screenshot is None:
                self.log("截图失败")
                time.sleep(retry_interval)
                continue
            
            # 图像匹配
            result = self.image_finder.find(screenshot, region)
            
            if result:
                img_x, img_y, confidence = result
                
                # 截图坐标转换为屏幕坐标
                window_left, window_top, _, _ = self.game_rect
                screen_x = window_left + img_x
                screen_y = window_top + img_y
                
                self.log(f"图像匹配: 截图({img_x}, {img_y}) → 屏幕({screen_x}, {screen_y}), 置信度: {confidence:.3f}")
                
                # 尝试前台点击（游戏可能需要激活窗口）
                self.log("尝试前台点击...")
                self.window_helper.send_click(screen_x, screen_y, background=False)
                
                # 等待并验证点击效果
                self.log("等待页面跳转...")
                time.sleep(2)
                
                # 再次截图检查TOUCH TO START是否消失
                new_screenshot = self.window_helper.capture()
                if new_screenshot is not None:
                    still_exists = self.image_finder.exists(new_screenshot, region)
                    if not still_exists:
                        self.log("✓ TOUCH TO START 已消失，页面跳转成功！")
                        return True
                    else:
                        self.log("TOUCH TO START 仍在，尝试再次点击...")
                else:
                    # 截图失败可能意味着页面已跳转
                    self.log("截图异常，可能已跳转")
                    return True
            else:
                self.log("未找到 TOUCH TO START")
            
            if i < retry_count - 1:
                self.log(f"等待{retry_interval}秒后重试...")
                time.sleep(retry_interval)
        
        return False
    
    def run(self):
        """执行自动化任务"""
        self.log("=" * 60)
        self.log("=== 棕色尘埃II 自动化脚本 ===")
        self.log("=" * 60)
        
        # 步骤1: 启动游戏
        self.log("\n步骤1: 检查/启动游戏")
        if not self.launch_game():
            ctypes.windll.user32.MessageBoxW(0, "无法启动游戏", "错误", 0x10)
            return False
        
        # 等待游戏加载
        self.log(f"等待游戏加载 {self.config.GAME_LAUNCH_WAIT}秒...")
        time.sleep(self.config.GAME_LAUNCH_WAIT)
        
        # 步骤2: 等待并点击TOUCH TO START
        self.log("\n步骤2: 等待TOUCH TO START")
        if not self.wait_for_touch_to_start():
            ctypes.windll.user32.MessageBoxW(0, "未能成功进入游戏", "失败", 0x10)
            return False
        
        self.log("\n" + "=" * 60)
        self.log("任务完成！")
        self.log("=" * 60)
        return True


def main():
    automation = GameAutomation()
    try:
        success = automation.run()
        return 0 if success else 1
    except KeyboardInterrupt:
        print("\n\n用户中断")
        return 130
    except Exception as e:
        print(f"\n程序出错: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
