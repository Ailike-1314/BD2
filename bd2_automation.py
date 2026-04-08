#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
棕色尘埃II (BrownDust II) 自动化游戏脚本
第一步：启动游戏并点击TOUCH TO START，验证小房子图标
"""

import os
import sys
import time
import subprocess
import traceback
from pathlib import Path

import cv2
import numpy as np
import pyautogui
import win32gui
import win32con
import win32api
import win32process
from PIL import ImageGrab, Image
import mss

# OCR库导入将在GameAutomation类中处理

# 配置参数
class Config:
    # 游戏执行文件路径
    GAME_EXE_PATH = r"E:\Neowiz\Browndust2\Browndust2_10000001\BrownDust II.exe"
    
    # 图片资源目录
    IMAGES_DIR = Path(__file__).parent / "images"
    
    # 超时设置（秒）
    LAUNCH_TIMEOUT = 180  # 游戏启动超时
    TOUCH_START_TIMEOUT = 60  # 等待TOUCH TO START出现的超时
    HOUSE_ICON_TIMEOUT = 30  # 等待小房子图标出现的超时
    
    # 重试设置
    MAX_RETRY_COUNT = 10  # 最大重试次数（从3次提高到10次）
    RETRY_INTERVAL = 10   # 重试间隔时间（秒）
    
    # 图像匹配阈值
    MATCH_THRESHOLD = 0.7  # 图像匹配阈值（0-1，越高越严格），降低到0.7提高容错
    
    # 游戏启动后等待时间
    GAME_LAUNCH_WAIT = 5   # 启动游戏后等待时间（秒）
    
    # OCR设置
    USE_OCR = True  # 是否使用OCR识别文字
    OCR_CONFIDENCE = 0.6  # OCR置信度阈值
    
    # 可视化设置
    DRAW_REGION_MARKERS = True  # 是否绘制检测区域标记
    REGION_MARKER_COLOR = (0, 255, 0)  # 区域标记颜色 (B, G, R)
    REGION_MARKER_THICKNESS = 2  # 区域标记线宽
    
    # 调试设置
    DEBUG_MODE = True  # 调试模式，保存截图和调试信息
    SAVE_SCREENSHOTS = True  # 是否保存截图

class GameAutomation:
    def __init__(self, config=None):
        self.config = config or Config()
        self.game_hwnd = None  # 游戏窗口句柄
        self.game_pid = None   # 游戏进程ID
        self.game_rect = None  # 游戏窗口位置和大小
        
        # 确保图片目录存在
        self.config.IMAGES_DIR.mkdir(parents=True, exist_ok=True)
        
        # 初始化pyautogui安全设置
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.5
        
        # 初始化OCR功能
        self.ocr_reader = None
        self.tesseract_available = False
        self.easyocr_available = False
        self.init_ocr()
    
    def init_ocr(self):
        """初始化OCR功能"""
        try:
            import easyocr
            self.ocr_reader = easyocr.Reader(['en'], gpu=False)
            self.easyocr_available = True
            self.log("EasyOCR初始化成功")
        except ImportError:
            self.easyocr_available = False
            self.log("EasyOCR未安装，OCR功能不可用", "WARNING")
        
        try:
            import pytesseract
            self.tesseract_available = True
            self.log("pytesseract可用")
        except ImportError:
            self.tesseract_available = False
            self.log("pytesseract未安装，备用OCR功能不可用", "WARNING")
    
    def find_touch_to_start_by_ocr(self, region):
        """
        使用OCR识别TOUCH TO START文字
        Args:
            region: 搜索区域
        Returns: True如果找到并点击成功，False如果失败
        """
        if not self.easyocr_available and not self.tesseract_available:
            self.log("OCR库未安装，无法使用OCR识别", "WARNING")
            return False
        
        try:
            # 截取区域截图
            left, top, right, bottom = region
            screenshot = pyautogui.screenshot(region=region)
            screenshot_np = np.array(screenshot)
            
            # 转换为OpenCV格式
            screenshot_cv = cv2.cvtColor(screenshot_np, cv2.COLOR_RGB2BGR)
            
            # 使用EasyOCR识别
            if self.easyocr_available:
                results = self.ocr_reader.readtext(screenshot_cv)
                
                for (bbox, text, prob) in results:
                    text_lower = text.lower()
                    # 查找包含"touch"和"start"的文字
                    if 'touch' in text_lower and 'start' in text_lower:
                        if prob >= self.config.OCR_CONFIDENCE:
                            # 计算中心点坐标
                            x_center = (bbox[0][0] + bbox[2][0]) / 2
                            y_center = (bbox[0][1] + bbox[2][1]) / 2
                            
                            # 转换为屏幕坐标
                            screen_x = left + x_center
                            screen_y = top + y_center
                            
                            self.log(f"OCR识别到TOUCH TO START文字，置信度: {prob:.3f}，位置: ({screen_x:.1f}, {screen_y:.1f})")
                            
                            # 点击识别到的位置
                            if self.click_at_position(screen_x, screen_y):
                                self.log("通过OCR成功点击TOUCH TO START按钮")
                                return True
            
            # 如果EasyOCR未找到，尝试使用pytesseract
            if self.tesseract_available:
                import pytesseract
                
                # 预处理图像以提高OCR准确率
                gray = cv2.cvtColor(screenshot_cv, cv2.COLOR_BGR2GRAY)
                _, threshold = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
                
                # 识别文字
                text = pytesseract.image_to_string(threshold, lang='eng')
                text_lower = text.lower()
                
                if 'touch' in text_lower and 'start' in text_lower:
                    # 获取文字位置
                    data = pytesseract.image_to_data(threshold, output_type=pytesseract.Output.DICT)
                    
                    for i in range(len(data['text'])):
                        word = data['text'][i].lower()
                        if 'touch' in word or 'start' in word:
                            if data['conf'][i] > self.config.OCR_CONFIDENCE * 100:  # pytesseract使用0-100的置信度
                                x = data['left'][i] + data['width'][i] // 2
                                y = data['top'][i] + data['height'][i] // 2
                                
                                # 转换为屏幕坐标
                                screen_x = left + x
                                screen_y = top + y
                                
                                self.log(f"pytesseract识别到TOUCH TO START文字，置信度: {data['conf'][i]/100:.3f}，位置: ({screen_x:.1f}, {screen_y:.1f})")
                                
                                # 点击识别到的位置
                                if self.click_at_position(screen_x, screen_y):
                                    self.log("通过pytesseract成功点击TOUCH TO START按钮")
                                    return True
            
            self.log("OCR未识别到TOUCH TO START文字")
            return False
            
        except Exception as e:
            self.log(f"OCR识别时出错: {e}", "ERROR")
            return False
        
    def log(self, message, level="INFO"):
        """日志输出"""
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] [{level}] {message}")
        
        if self.config.DEBUG_MODE and self.config.SAVE_SCREENSHOTS:
            # 保存到日志文件
            log_file = Path(__file__).parent / "automation.log"
            with open(log_file, "a", encoding="utf-8") as f:
                f.write(f"[{timestamp}] [{level}] {message}\n")
    
    def find_game_window(self, window_title="BrownDust II"):
        """
        查找游戏窗口句柄
        Returns: (hwnd, window_rect, pid) or (None, None, None)
        """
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
                # 获取窗口矩形
                left, top, right, bottom = win32gui.GetWindowRect(hwnd)
                rect = (left, top, right, bottom)
                
                # 获取进程ID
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
            # 使用subprocess启动游戏
            process = subprocess.Popen(
                [self.config.GAME_EXE_PATH],
                shell=True,
                creationflags=subprocess.CREATE_NEW_CONSOLE
            )
            self.game_pid = process.pid
            self.log(f"游戏启动成功，PID: {self.game_pid}")
            
            # 等待游戏窗口出现
            start_time = time.time()
            while time.time() - start_time < self.config.LAUNCH_TIMEOUT:
                hwnd, rect, pid = self.find_game_window()
                if hwnd:
                    self.game_hwnd = hwnd
                    self.game_rect = rect
                    self.log(f"游戏窗口已出现，句柄: {hwnd}")
                    return True
                time.sleep(2)
            
            self.log(f"游戏启动超时（{self.config.LAUNCH_TIMEOUT}秒）", "ERROR")
            return False
            
        except Exception as e:
            self.log(f"启动游戏时出错: {e}", "ERROR")
            return False
    
    def activate_game_window(self):
        """激活游戏窗口（置顶）"""
        if not self.game_hwnd:
            self.log("游戏窗口句柄不存在，无法激活", "WARNING")
            return False
        
        try:
            # 如果窗口最小化，先恢复
            if win32gui.IsIconic(self.game_hwnd):
                win32gui.ShowWindow(self.game_hwnd, win32con.SW_RESTORE)
            
            # 激活窗口（置顶）
            win32gui.SetForegroundWindow(self.game_hwnd)
            win32gui.BringWindowToTop(self.game_hwnd)
            
            # 等待窗口激活
            time.sleep(1)
            self.log("游戏窗口已激活")
            return True
            
        except Exception as e:
            self.log(f"激活游戏窗口时出错: {e}", "ERROR")
            return False
    
    def capture_window_screenshot(self, save_path=None):
        """
        捕获游戏窗口截图
        Returns: PIL Image对象
        """
        if not self.game_hwnd or not self.game_rect:
            self.log("游戏窗口信息不完整，无法截图", "WARNING")
            return None
        
        try:
            # 使用mss进行高效截图
            with mss.mss() as sct:
                # 获取窗口区域
                left, top, right, bottom = self.game_rect
                monitor = {
                    "top": top,
                    "left": left,
                    "width": right - left,
                    "height": bottom - top
                }
                
                # 截图
                sct_img = sct.grab(monitor)
                img = Image.frombytes("RGB", sct_img.size, sct_img.rgb)
                
                # 如果需要保存
                if save_path and self.config.SAVE_SCREENSHOTS:
                    img.save(save_path)
                    self.log(f"截图已保存: {save_path}")
                
                return img
                
        except Exception as e:
            self.log(f"截图时出错: {e}", "ERROR")
            return None
    
    def find_image_on_screen(self, template_path, region=None, threshold=None):
        """
        在屏幕上查找模板图片
        Args:
            template_path: 模板图片路径
            region: 搜索区域 (left, top, right, bottom)，默认为整个游戏窗口
            threshold: 匹配阈值，默认为配置中的阈值
        Returns: (匹配位置x, y, 匹配度) 或 (None, None, 0)
        """
        if threshold is None:
            threshold = self.config.MATCH_THRESHOLD
        
        # 确定搜索区域
        if region is None and self.game_rect:
            left, top, right, bottom = self.game_rect
            region = (left, top, right, bottom)
        
        try:
            # 加载模板图片
            if not os.path.exists(template_path):
                self.log(f"模板图片不存在: {template_path}", "WARNING")
                return None, None, 0
            
            template = cv2.imread(template_path, cv2.IMREAD_UNCHANGED)
            if template is None:
                self.log(f"无法加载模板图片: {template_path}", "WARNING")
                return None, None, 0
            
            # 截取屏幕区域
            if region:
                screenshot = pyautogui.screenshot(region=region)
            else:
                screenshot = pyautogui.screenshot()
            
            screenshot_np = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
            
            # 进行模板匹配
            result = cv2.matchTemplate(screenshot_np, template, cv2.TM_CCOEFF_NORMED)
            min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
            
            if max_val >= threshold:
                # 计算中心点坐标
                h, w = template.shape[:2]
                center_x = max_loc[0] + w // 2
                center_y = max_loc[1] + h // 2
                
                if region:
                    center_x += region[0]
                    center_y += region[1]
                
                self.log(f"找到模板图片 '{os.path.basename(template_path)}' "
                        f"位置: ({center_x}, {center_y}), 匹配度: {max_val:.3f}")
                return center_x, center_y, max_val
            else:
                return None, None, max_val
                
        except Exception as e:
            self.log(f"图像匹配时出错: {e}", "ERROR")
            return None, None, 0
    
    def click_at_position(self, x, y, button="left", delay=0.5):
        """
        在指定位置点击
        Args:
            x, y: 点击坐标
            button: 鼠标按钮 ("left", "right", "middle")
            delay: 点击后延迟（秒）
        """
        try:
            # 确保游戏窗口激活
            self.activate_game_window()
            time.sleep(0.2)
            
            # 移动鼠标并点击
            pyautogui.moveTo(x, y, duration=0.2)
            pyautogui.click(x, y, button=button)
            
            self.log(f"点击位置: ({x}, {y})")
            time.sleep(delay)
            return True
            
        except Exception as e:
            self.log(f"点击时出错: {e}", "ERROR")
            return False
    
    def find_and_click_touch_to_start(self, retry_count=0):
        """
        查找并点击TOUCH TO START按钮
        Returns: True如果点击成功，False如果失败
        """
        self.log(f"开始查找TOUCH TO START按钮 (重试 {retry_count + 1}/{self.config.MAX_RETRY_COUNT})")
        
        # 根据窗口句柄获取尺寸，按中心点四分窗口，在右下角四分之一区域内识别
        if not self.game_rect:
            self.log("游戏窗口位置未知，无法确定搜索区域", "ERROR")
            return False
        
        # 获取窗口矩形
        window_left, window_top, window_right, window_bottom = self.game_rect
        window_width = window_right - window_left
        window_height = window_bottom - window_top
        
        # 计算窗口中心点（精确的四分点）
        window_center_x = window_left + window_width // 2
        window_center_y = window_top + window_height // 2
        
        # 四分窗口后的右下角区域：从中心点到右下角
        # 注意：使用整数坐标，确保区域完全在窗口内
        region_left = window_center_x
        region_top = window_center_y
        region_right = window_right
        region_bottom = window_bottom
        
        region = (region_left, region_top, region_right, region_bottom)
        region_width = region_right - region_left
        region_height = region_bottom - region_top
        
        self.log(f"窗口信息: 位置=({window_left},{window_top},{window_right},{window_bottom}), 尺寸={window_width}x{window_height}")
        self.log(f"窗口中心点: ({window_center_x}, {window_center_y})")
        self.log(f"四分窗口右下角区域: {region}, 区域尺寸={region_width}x{region_height}")
        self.log(f"区域范围: X[{region_left}-{region_right}], Y[{region_top}-{region_bottom}]")
        
        # 绘制区域标记（如果启用）
        if self.config.DRAW_REGION_MARKERS:
            self.draw_region_marker(region, "TOUCH_TO_START区域")
        
        # 这里需要TOUCH TO START的模板图片
        # 暂时使用占位符，实际使用时需要提供截图
        template_path = self.config.IMAGES_DIR / "touch_to_start.png"
        
        if not template_path.exists():
            self.log(f"TOUCH TO START模板图片不存在: {template_path}", "WARNING")
            self.log("请将游戏截图保存为 'touch_to_start.png' 到 images 目录", "INFO")
            return False
        
        # 搜索TOUCH TO START
        start_time = time.time()
        while time.time() - start_time < self.config.TOUCH_START_TIMEOUT:
            x, y, confidence = self.find_image_on_screen(
                str(template_path), 
                region=region
            )
            
            if x and y:
                # 找到按钮，点击
                if self.click_at_position(x, y):
                    self.log("成功点击TOUCH TO START按钮")
                    return True
                else:
                    self.log("点击TOUCH TO START按钮失败", "WARNING")
            
            # 等待配置的间隔时间后重试
            self.log(f"等待{self.config.RETRY_INTERVAL}秒后重试...")
            time.sleep(self.config.RETRY_INTERVAL)
        
        self.log(f"在{self.config.TOUCH_START_TIMEOUT}秒内未找到TOUCH TO START按钮", "WARNING")
        
        # 如果启用OCR，尝试使用OCR识别
        if self.config.USE_OCR:
            self.log("尝试使用OCR识别TOUCH TO START文字...")
            if self.find_touch_to_start_by_ocr(region):
                return True
        
        return False
    
    def verify_house_icon(self):
        """
        验证小房子图标是否出现（表示成功进入游戏）
        Returns: True如果找到小房子图标，False如果未找到
        """
        self.log("开始验证小房子图标")
        
        # 根据窗口句柄获取尺寸，按中心点四分窗口，在右上角四分之一区域内识别
        if not self.game_rect:
            self.log("游戏窗口位置未知，无法确定搜索区域", "ERROR")
            return False
        
        # 获取窗口矩形
        window_left, window_top, window_right, window_bottom = self.game_rect
        window_width = window_right - window_left
        window_height = window_bottom - window_top
        
        # 计算窗口中心点（精确的四分点）
        window_center_x = window_left + window_width // 2
        window_center_y = window_top + window_height // 2
        
        # 四分窗口后的右上角区域：从左上角到中心点
        # 注意：使用整数坐标，确保区域完全在窗口内
        region_left = window_center_x
        region_top = window_top
        region_right = window_right
        region_bottom = window_center_y
        
        region = (region_left, region_top, region_right, region_bottom)
        region_width = region_right - region_left
        region_height = region_bottom - region_top
        
        self.log(f"窗口信息: 位置=({window_left},{window_top},{window_right},{window_bottom}), 尺寸={window_width}x{window_height}")
        self.log(f"窗口中心点: ({window_center_x}, {window_center_y})")
        self.log(f"四分窗口右上角区域: {region}, 区域尺寸={region_width}x{region_height}")
        self.log(f"区域范围: X[{region_left}-{region_right}], Y[{region_top}-{region_bottom}]")
        
        # 绘制区域标记（如果启用）
        if self.config.DRAW_REGION_MARKERS:
            self.draw_region_marker(region, "HOUSE_ICON区域")
        
        # 小房子图标模板图片（注意：实际文件名是house_ico.png）
        template_path = self.config.IMAGES_DIR / "house_ico.png"
        
        if not template_path.exists():
            self.log(f"小房子图标模板图片不存在: {template_path}", "WARNING")
            self.log("请将小房子图标截图保存为 'house_ico.png' 到 images 目录", "INFO")
            return False
        
        # 搜索小房子图标
        start_time = time.time()
        while time.time() - start_time < self.config.HOUSE_ICON_TIMEOUT:
            x, y, confidence = self.find_image_on_screen(
                str(template_path), 
                region=region
            )
            
            if x and y:
                self.log(f"成功找到小房子图标，位置: ({x}, {y})，匹配度: {confidence:.3f}")
                return True
            
            # 等待一段时间后重试
            time.sleep(2)
        
        self.log(f"在{self.config.HOUSE_ICON_TIMEOUT}秒内未找到小房子图标", "WARNING")
        return False
    
    def run_first_task(self):
        """
        执行第一个任务模块：
        1. 启动游戏
        2. 等待TOUCH TO START出现并点击
        3. 验证小房子图标
        """
        self.log("=== 开始执行第一个任务模块 ===")
        
        # 步骤1: 启动游戏
        self.log("步骤1: 启动游戏")
        if not self.launch_game():
            self.log("游戏启动失败", "ERROR")
            return False
        
        # 等待游戏完全加载（使用配置的等待时间）
        self.log(f"等待游戏加载 {self.config.GAME_LAUNCH_WAIT}秒...")
        time.sleep(self.config.GAME_LAUNCH_WAIT)
        
        # 步骤2: 查找并点击TOUCH TO START按钮（带重试）
        for retry in range(self.config.MAX_RETRY_COUNT):
            self.log(f"步骤2: 尝试点击TOUCH TO START按钮 (第{retry + 1}次尝试)")
            
            if self.find_and_click_touch_to_start(retry):
                # 点击成功，等待进入游戏
                self.log("等待进入游戏...")
                time.sleep(5)
                
                # 步骤3: 验证小房子图标
                self.log("步骤3: 验证小房子图标")
                if self.verify_house_icon():
                    self.log("成功进入游戏！小房子图标已出现")
                    return True
                else:
                    self.log("小房子图标未出现，可能未成功进入游戏", "WARNING")
            
            # 如果失败，等待配置的间隔时间后重试
            if retry < self.config.MAX_RETRY_COUNT - 1:
                self.log(f"等待{self.config.RETRY_INTERVAL}秒后重试 ({retry + 1}/{self.config.MAX_RETRY_COUNT})")
                time.sleep(self.config.RETRY_INTERVAL)
        
        # 所有重试都失败
        self.log(f"任务失败：{self.config.MAX_RETRY_COUNT}次重试后仍无法进入游戏", "ERROR")
        return False
    
    def save_current_screenshot(self, filename):
        """保存当前截图到文件"""
        if not self.game_rect:
            self.log("无法保存截图：游戏窗口位置未知", "WARNING")
            return False
        
        try:
            screenshot = self.capture_window_screenshot()
            if screenshot:
                save_path = self.config.IMAGES_DIR / filename
                screenshot.save(save_path)
                self.log(f"截图已保存: {save_path}")
                return True
        except Exception as e:
            self.log(f"保存截图时出错: {e}", "WARNING")
        
        return False
    
    def draw_region_marker(self, region, region_name):
        """
        绘制检测区域标记并保存截图
        Args:
            region: 区域坐标 (left, top, right, bottom)
            region_name: 区域名称，用于文件名
        Returns: 保存的文件路径或None
        """
        if not self.config.DRAW_REGION_MARKERS:
            return None
        
        try:
            left, top, right, bottom = region
            region_width = right - left
            region_height = bottom - top
            
            # 截取整个游戏窗口
            if not self.game_rect:
                self.log("无法绘制区域标记：游戏窗口位置未知", "WARNING")
                return None
            
            # 获取窗口尺寸和中心点信息
            game_left, game_top, game_right, game_bottom = self.game_rect
            window_width = game_right - game_left
            window_height = game_bottom - game_top
            window_center_x = game_left + window_width // 2
            window_center_y = game_top + window_height // 2
            
            self.log(f"窗口信息: 位置={self.game_rect}, 尺寸={window_width}x{window_height}, 中心点=({window_center_x},{window_center_y})")
            self.log(f"检测区域: {region}, 区域尺寸={region_width}x{region_height}")
            
            # 获取游戏窗口截图
            screenshot = self.capture_window_screenshot()
            if screenshot is None:
                self.log("无法获取游戏窗口截图", "WARNING")
                return None
            
            # 转换为OpenCV格式
            screenshot_cv = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
            
            # 绘制区域标记
            # 计算相对于游戏窗口的坐标
            rel_left = left - game_left
            rel_top = top - game_top
            rel_right = right - game_left
            rel_bottom = bottom - game_top
            
            # 确保坐标在图像范围内
            img_height, img_width = screenshot_cv.shape[:2]
            rel_left = max(0, min(rel_left, img_width - 1))
            rel_top = max(0, min(rel_top, img_height - 1))
            rel_right = max(0, min(rel_right, img_width - 1))
            rel_bottom = max(0, min(rel_bottom, img_height - 1))
            
            # 绘制矩形框
            color = self.config.REGION_MARKER_COLOR
            thickness = self.config.REGION_MARKER_THICKNESS
            cv2.rectangle(screenshot_cv, 
                         (rel_left, rel_top), 
                         (rel_right, rel_bottom), 
                         color, thickness)
            
            # 添加区域名称标签
            font = cv2.FONT_HERSHEY_SIMPLEX
            font_scale = 0.7
            label = f"{region_name} ({region_width}x{region_height})"
            
            # 计算标签位置
            label_size = cv2.getTextSize(label, font, font_scale, 2)[0]
            label_x = rel_left + 5
            label_y = rel_top - 10 if rel_top > 30 else rel_top + 30
            
            # 绘制标签背景
            cv2.rectangle(screenshot_cv,
                         (label_x - 2, label_y - label_size[1] - 2),
                         (label_x + label_size[0] + 2, label_y + 2),
                         color, -1)  # 填充矩形
            
            # 绘制标签文字
            cv2.putText(screenshot_cv, label,
                       (label_x, label_y),
                       font, font_scale, (255, 255, 255), 2, cv2.LINE_AA)
            
            # 添加中心十字标记
            center_x = rel_left + (rel_right - rel_left) // 2
            center_y = rel_top + (rel_bottom - rel_top) // 2
            cross_size = 10
            cv2.line(screenshot_cv, 
                    (center_x - cross_size, center_y), 
                    (center_x + cross_size, center_y), 
                    color, thickness)
            cv2.line(screenshot_cv, 
                    (center_x, center_y - cross_size), 
                    (center_x, center_y + cross_size), 
                    color, thickness)
            
            # 保存标记后的截图（保存到当前目录，而不是images子目录）
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            filename = f"region_{region_name}_{timestamp}.png"
            save_path = Path(__file__).parent / filename
            
            cv2.imwrite(str(save_path), screenshot_cv)
            self.log(f"区域标记截图已保存: {save_path}")
            
            # 同时保存区域信息到文本文件
            info_file = Path(__file__).parent / f"region_{region_name}_{timestamp}.txt"
            with open(info_file, "w", encoding="utf-8") as f:
                f.write(f"区域名称: {region_name}\n")
                f.write(f"屏幕坐标: ({left}, {top}, {right}, {bottom})\n")
                f.write(f"相对坐标: ({rel_left}, {rel_top}, {rel_right}, {rel_bottom})\n")
                f.write(f"区域尺寸: {region_width} x {region_height}\n")
                f.write(f"区域中心点: ({left + region_width//2}, {top + region_height//2})\n")
                f.write(f"游戏窗口: {self.game_rect}\n")
                f.write(f"窗口尺寸: {window_width} x {window_height}\n")
                f.write(f"窗口中心点: ({window_center_x}, {window_center_y})\n")
                f.write(f"时间戳: {timestamp}\n")
            
            self.log(f"区域信息已保存: {info_file}")
            return save_path
            
        except Exception as e:
            self.log(f"绘制区域标记时出错: {e}", "WARNING")
            return None

def main():
    """主函数"""
    print("=" * 60)
    print("棕色尘埃II (BrownDust II) 自动化脚本")
    print("=" * 60)
    
    # 创建自动化实例
    automation = GameAutomation()
    
    try:
        # 执行第一个任务
        success = automation.run_first_task()
        
        if success:
            print("\n" + "=" * 60)
            print("任务执行成功！游戏已启动并进入主界面。")
            print("=" * 60)
            return 0
        else:
            print("\n" + "=" * 60)
            print("任务执行失败！请检查游戏状态和截图。")
            print("=" * 60)
            return 1
            
    except KeyboardInterrupt:
        print("\n\n用户中断，退出程序。")
        return 130
    except Exception as e:
        print(f"\n\n程序出错: {e}")
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())