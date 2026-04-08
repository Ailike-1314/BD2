# 棕色尘埃II (BrownDust II) 自动化脚本

这是一个用于自动化棕色尘埃II (BrownDust II) 游戏的Python脚本，支持Windows 11系统。

## 功能概述

目前实现的功能模块：
1. **游戏启动与初始化**：自动启动BrownDust II游戏
2. **TOUCH TO START点击**：检测并点击游戏加载完成后的TOUCH TO START按钮
3. **游戏进入验证**：通过检测右上角小房子图标验证是否成功进入游戏主界面
4. **重试机制**：提供3次重试机会，每次失败等待30秒后重试

## 环境要求

### 系统环境
- Windows 11
- Python 3.11+ (推荐使用Anaconda环境)
- 已安装BrownDust II游戏 (默认路径: `E:\Neowiz\Browndust2\Browndust2_10000001\BrownDust II.exe`)

### Python环境 (bd2auto)
使用以下命令激活环境：
```bash
conda activate bd2auto
```

已安装的必要包：
- opencv-python (图像处理)
- pyautogui (自动化控制)
- pywin32 (Windows API调用)
- pillow (图像处理)
- mss (高效截图)
- numpy (数值计算)

## 文件结构

```
D:\BD2\
├── bd2_automation.py     # 主自动化脚本
├── capture_screenshots.py # 截图辅助工具
├── README.md             # 说明文档
└── images\               # 模板图片目录
    ├── touch_to_start.png # TOUCH TO START按钮模板
    └── house_icon.png     # 小房子图标模板
```

## 快速开始

### 步骤1：准备模板图片

1. **运行截图辅助工具**：
   ```bash
   conda activate bd2auto
   python capture_screenshots.py
   ```

2. **捕获TOUCH TO START按钮截图**：
   - 在菜单中选择选项1
   - 确保游戏处于加载完成状态，右下角显示"TOUCH TO START"
   - 按照提示捕获截图

3. **捕获小房子图标截图**：
   - 在菜单中选择选项2
   - 确保游戏已进入主界面，右上角有小房子图标
   - 按照提示捕获截图

### 步骤2：配置游戏路径

如果需要修改游戏执行文件路径，编辑 `bd2_automation.py` 中的配置：
```python
class Config:
    GAME_EXE_PATH = r"E:\Neowiz\Browndust2\Browndust2_10000001\BrownDust II.exe"
```

### 步骤3：运行自动化脚本

```bash
conda activate bd2auto
python bd2_automation.py
```

## 脚本执行流程

1. **启动游戏**：通过subprocess启动BrownDust II
2. **查找游戏窗口**：使用Windows API获取游戏窗口句柄和位置
3. **等待TOUCH TO START**：
   - 在游戏窗口右下角四分之一区域搜索模板图片
   - 找到后自动点击
   - 最多等待60秒
4. **验证进入游戏**：
   - 点击TOUCH TO START后等待5秒
   - 在游戏窗口右上角四分之一区域搜索小房子图标
   - 找到则任务成功
5. **重试机制**：
   - 如果TOUCH TO START点击失败，等待30秒后重试
   - 最多重试3次
   - 所有重试失败后任务结束

## 关键技术点

### 1. 窗口句柄操作
- 使用`win32gui`查找游戏窗口
- 通过窗口句柄操作窗口（激活、置顶）
- 即使窗口被遮挡也能正常操作

### 2. 图像识别
- 使用OpenCV的模板匹配功能
- 支持透明度通道（PNG格式）
- 可配置匹配阈值（默认0.8）
- 区域限定搜索提高效率和准确性

### 3. 高效截图
- 使用`mss`库进行快速屏幕捕获
- 支持指定窗口区域截图
- 避免全屏截图带来的性能开销

### 4. 日志系统
- 详细的日志输出
- 自动保存到`automation.log`文件
- 支持调试信息保存

## 配置参数

在`Config`类中可以调整以下参数：

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `GAME_EXE_PATH` | `E:\Neowiz\...` | 游戏执行文件路径 |
| `LAUNCH_TIMEOUT` | 180秒 | 游戏启动超时时间 |
| `TOUCH_START_TIMEOUT` | 60秒 | 等待TOUCH TO START出现的超时 |
| `HOUSE_ICON_TIMEOUT` | 30秒 | 等待小房子图标出现的超时 |
| `MAX_RETRY_COUNT` | 3次 | 最大重试次数 |
| `MATCH_THRESHOLD` | 0.8 | 图像匹配阈值(0-1) |
| `DEBUG_MODE` | True | 调试模式 |
| `SAVE_SCREENSHOTS` | True | 是否保存截图 |

## 调试和问题排查

### 常见问题

1. **游戏窗口找不到**
   - 确保游戏标题包含"BrownDust II"
   - 检查游戏是否成功启动
   - 查看日志中的窗口查找信息

2. **图像匹配失败**
   - 检查模板图片质量
   - 调整`MATCH_THRESHOLD`参数
   - 确保游戏分辨率与截图时一致
   - 检查模板图片是否在`images`目录中

3. **点击无效**
   - 确保游戏窗口激活状态
   - 检查窗口是否被其他程序遮挡
   - 查看坐标计算是否正确

### 调试功能

启用调试模式可以：
- 保存每次操作的截图
- 记录详细的日志信息
- 输出匹配度和坐标信息

## 安全注意事项

1. **防封号建议**：
   - 避免过于频繁的操作
   - 添加随机延迟和变化
   - 不要长时间连续运行

2. **系统安全**：
   - 脚本仅操作游戏窗口
   - 不会修改游戏文件
   - 使用安全的自动化库

## 后续开发计划

计划中的功能模块：
1. **日常任务自动化**：签到、领取奖励等
2. **战斗循环**：自动刷副本
3. **角色管理**：自动升级、装备管理
4. **UI界面**：提供可视化控制面板

## 技术支持

如遇问题：
1. 检查`automation.log`文件中的错误信息
2. 确保所有依赖包已正确安装
3. 验证模板图片质量和位置
4. 确认游戏路径正确

## 免责声明

本脚本仅供学习和研究用途。使用自动化脚本可能违反游戏服务条款，使用者需自行承担风险。开发者和作者不对因使用本脚本导致的任何后果负责。

---

*最后更新：2026年3月29日*