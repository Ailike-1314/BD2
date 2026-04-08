#!/usr/bin/env python3
"""测试窗口截图功能"""
import win32gui
import win32process
import ctypes
from ctypes import windll, Structure, sizeof, byref, c_int, c_void_p, POINTER, c_ubyte
from ctypes.wintypes import DWORD, WORD, HBITMAP, HDC, HWND, RECT
import numpy as np
import cv2
from pathlib import Path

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

def find_window(title):
    result = []
    def callback(hwnd, _):
        if win32gui.IsWindowVisible(hwnd):
            t = win32gui.GetWindowText(hwnd)
            if title.lower() in t.lower():
                result.append(hwnd)
    win32gui.EnumWindows(callback, None)
    return result

print("查找游戏窗口...")
windows = find_window('BrownDust')
if windows:
    hwnd = windows[0]
    rect = win32gui.GetWindowRect(hwnd)
    print(f"找到窗口: {hwnd}, 位置: {rect}")
    
    left, top, right, bottom = rect
    width = right - left
    height = bottom - top
    
    print(f"窗口尺寸: {width}x{height}")
    
    user32 = windll.user32
    gdi32 = windll.gdi32
    
    # 获取DC
    hwndDC = user32.GetDC(hwnd)
    memDC = gdi32.CreateCompatibleDC(hwndDC)
    saveBitMap = gdi32.CreateCompatibleBitmap(hwndDC, width, height)
    gdi32.SelectObject(memDC, saveBitMap)
    
    # 截图 - 先尝试PrintWindow
    result = user32.PrintWindow(hwnd, memDC, 0)
    print(f"PrintWindow结果: {result}")
    
    if result == 0:
        # 如果PrintWindow失败，使用BitBlt
        print("PrintWindow失败，使用BitBlt")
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
        img_array.ctypes.data_as(ctypes.POINTER(ctypes.c_ubyte)),
        byref(bmi), 0
    )
    
    print(f"GetDIBits返回: {lines}")
    
    if lines > 0:
        # BGRA转BGR
        screenshot = cv2.cvtColor(img_array, cv2.COLOR_BGRA2BGR)
        
        # 保存
        save_path = Path('tmp') / 'test_screenshot.png'
        save_path.parent.mkdir(exist_ok=True)
        cv2.imwrite(str(save_path), screenshot)
        print(f"测试截图已保存到: {save_path}")
        print(f"截图尺寸: {screenshot.shape}")
    else:
        print("错误: GetDIBits失败")
    
    # 清理
    gdi32.DeleteObject(saveBitMap)
    gdi32.DeleteDC(memDC)
    user32.ReleaseDC(hwnd, hwndDC)
else:
    print("未找到游戏窗口")