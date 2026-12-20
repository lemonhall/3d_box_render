# 3D Bounding Box Renderer

> 一个专业的3D边界框可视化工具，基于相机投影原理实现真实的3D物体框架渲染

[![Python](https://img.shields.io/badge/Python-3.7+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## 📖 项目简介

本项目实现了基于相机内参的3D边界框渲染器，支持将空间物体的3D坐标信息投影到2D图像平面上，常用于计算机视觉、机器人感知、增强现实等领域。

核心特性：
- � **精确投影**：基于相机内参矩阵的透视投影算法
- 🔄 **完整旋转支持**：支持pitch、yaw、roll三轴旋转
- 📐 **标准坐标系**：遵循相机坐标系标准（右手坐标系）
- �️ **友好界面**：提供直观的图形界面，无需编程即可使用
- 📊 **兼容性强**：兼容Qwen3-VL等视觉语言模型的3D输出格式

## � 快速开始

### 环境要求

- Python 3.7 或更高版本
- 支持的操作系统：Windows, Linux, macOS

### 安装依赖

```bash
pip install -r requirements.txt
```

主要依赖：
- `numpy` - 数学计算和矩阵运算
- `opencv-python` - 图像处理和绘制
- `Pillow` - 图像加载和保存
- `tkinter` - GUI界面（Python标准库）

### 启动应用

```bash
python main.py
```

## 📚 使用指南

### 基本工作流

1. **加载图像**：选择包含目标物体的图片
2. **输入3D数据**：提供物体的3D边界框参数（JSON格式）
3. **渲染可视化**：系统自动生成相机参数并渲染3D框架
4. **保存结果**：导出带有3D标注的图像

### 数据格式说明

本项目支持两种JSON数据格式：

#### 格式1：数组格式（推荐，与Qwen3-VL兼容）

```json
{
    "bbox_3d": [0.0, 0.06, 0.32, 0.07, 0.1, 0.07, 0.84, -0.09, -0.95],
    "label": "药瓶"
}
```

数组元素定义：
```
[x, y, z, x_size, y_size, z_size, pitch, yaw, roll]
```

- **位置** (x, y, z)：物体中心在相机坐标系中的坐标（单位：米）
- **尺寸** (x_size, y_size, z_size)：物体的长宽高（单位：米）
- **旋转** (pitch, yaw, roll)：绕X、Y、Z轴的旋转角度（单位：弧度，需乘以180转为度数）

#### 格式2：对象格式（传统格式）

```json
{
    "category": "药瓶",
    "bbox_3d": {
        "x": 0.0,
        "y": 0.06,
        "z": 0.32,
        "width": 0.07,
        "height": 0.1,
        "depth": 0.07,
        "pitch": 0.84,
        "yaw": -0.09,
        "roll": -0.95
    }
}
```

### 坐标系约定

本项目采用**相机坐标系**（Camera Coordinate System）：

```
        Y (向下)
        |
        |
        |________ X (向右)
       /
      /
     Z (向前，朝向场景)
```

- **X轴**：指向图像右侧
- **Y轴**：指向图像下方
- **Z轴**：从相机指向场景（深度方向）

### 相机参数

程序会自动生成相机内参矩阵，基于假设的60°视场角（FOV）：

```python
fx = width / (2 * tan(FOV/2))  # X方向焦距
fy = height / (2 * tan(FOV/2)) # Y方向焦距
cx = width / 2                  # 图像中心X坐标
cy = height / 2                 # 图像中心Y坐标
```

如需使用真实相机参数，可在代码中修改 `generate_camera_params()` 函数。

## 🏗️ 项目架构

```
3d_box_render/
├── main.py                      # GUI主程序入口
├── renderer.py                  # 核心渲染引擎
│   ├── Box3DRenderer           # 传统渲染器类
│   └── render_3d_box_official  # 官方标准渲染函数
├── box_3d.py                   # 3D几何计算模块
│   ├── Box3D                   # 3D盒子数学模型
│   └── CameraProjection        # 相机投影变换
├── 3d_grounding.ipynb          # Qwen3-VL官方示例notebook
├── requirements.txt            # Python依赖清单
└── README.md                   # 项目文档
```

### 核心模块

#### 📦 renderer.py - 渲染引擎

**`render_3d_box_official(image_array, bbox_data, cam_params)`**

基于官方实现的标准渲染函数：
- 严格按照相机投影原理进行透视变换
- 支持完整的3轴旋转（pitch-yaw-roll顺序）
- 自动处理角度单位转换（弧度→度数×180）
- 兼容Qwen3-VL等模型的输出格式

**`Box3DRenderer`**

传统面向对象渲染器，提供额外功能：
- 坐标轴可视化
- 信息文字叠加
- 多种颜色方案

#### 🧮 box_3d.py - 几何计算

**`Box3D`**
- 3D盒子的顶点计算
- 旋转矩阵变换（ZYX欧拉角）
- 边线拓扑关系管理

**`CameraProjection`**
- 3D→2D透视投影
- 相机内参矩阵应用
- 可见性判断

#### 🖥️ main.py - 用户界面

基于Tkinter的图形界面：
- 图像加载与预览
- JSON数据编辑器
- 实时渲染预览
- 结果导出

## 🔬 技术原理

### 透视投影公式

给定3D点 P(X, Y, Z) 在相机坐标系中的坐标，其在图像平面上的投影点 p(u, v) 计算如下：

```
u = fx * (X / Z) + cx
v = fy * (Y / Z) + cy
```

其中：
- `(fx, fy)` - 焦距（像素单位）
- `(cx, cy)` - 主点（图像中心）
- `Z` - 深度（必须 > 0）

### 旋转变换顺序

本项目采用 **pitch → yaw → roll** 的旋转顺序（XYZ欧拉角）：

1. **Pitch**（俯仰）：绕X轴旋转
2. **Yaw**（偏航）：绕Y轴旋转
3. **Roll**（滚转）：绕Z轴旋转

### 关键算法特性

✅ **角度归一化**：输入角度自动乘以180进行单位转换  
✅ **深度缩放**：可调节深度比例以优化显示效果  
✅ **边缘裁剪**：自动过滤相机后方的点（Z ≤ 0）  
✅ **鲁棒渲染**：处理部分角点不可见的情况

## 📊 示例与测试

### 快速测试

运行内置测试脚本：

```bash
python test_app.py
```

将生成测试图像并验证：
- JSON解析正确性
- 渲染管线完整性
- 输出图像质量

### 命令行使用

```python
import cv2
import numpy as np
from renderer import render_3d_box_official

# 加载图像
image = cv2.imread('example.jpg')

# 定义3D边界框
bbox_data = {
    "bbox_3d": [0.0, 0.06, 0.32, 0.07, 0.1, 0.07, 0.84, -0.09, -0.95],
    "label": "药瓶"
}

# 生成相机参数（FOV=60°）
h, w = image.shape[:2]
fx = fy = w / (2 * np.tan(np.radians(30)))
cam_params = {'fx': fx, 'fy': fy, 'cx': w/2, 'cy': h/2}

# 渲染
result = render_3d_box_official(image, bbox_data, cam_params)
cv2.imwrite('result.jpg', result)
```

## ⚙️ 配置与调优

### 调整深度缩放

如果渲染的框太大或太小，可以修改 `renderer.py` 中的 `depth_scale` 参数：

```python
depth_scale = 2.0  # 增大此值使框变小（物体看起来更远）
```

### 自定义相机参数

在 `main.py` 的 `generate_camera_params()` 函数中修改：

```python
def generate_camera_params(image, fx=800, fy=800, cx=None, cy=None, fov=60):
    # 使用真实相机标定参数
    ...
```

### 修改视场角

```python
cam_params = generate_camera_params(image, fov=45)  # 45度视场角
```

## 🐛 故障排除

| 问题 | 可能原因 | 解决方案 |
|------|---------|---------|
| 框太大/太小 | 深度值不合理 | 调整 `depth_scale` 参数 |
| 框位置偏移 | 相机参数不匹配 | 使用真实相机内参 |
| 渲染失败 | JSON格式错误 | 检查数组长度和字段名 |
| 角点缺失 | Z值为负 | 检查物体是否在相机前方 |
| 角度异常 | 单位未转换 | 确认已乘以180 |

## 🤝 兼容性说明

### 支持的模型输出

- ✅ Qwen3-VL (Qwen/Qwen2-VL-7B-Instruct)
- ✅ 标准3D检测模型（KITTI格式）
- ✅ 自定义3D标注工具

### 输入图像格式

支持所有PIL/OpenCV兼容格式：
- JPEG, PNG, BMP, TIFF, GIF
- RGB/BGR色彩空间自动转换

## 📄 许可证

本项目采用 MIT 许可证。详见 [LICENSE](LICENSE) 文件。

## 🙏 致谢

- 投影算法参考自Qwen3-VL官方实现
- 界面设计灵感来自经典CV标注工具
- 感谢开源社区的宝贵贡献

## 📮 联系方式

如有问题或建议，欢迎提交 [Issue](https://github.com/lemonhall/3d_box_render/issues) 或 Pull Request。

---

⭐ 如果这个项目对你有帮助，请给个 Star！

---

> **License notice (2026-12-20):** this repository is licensed under the **MIT + NO CLAUDE License (MITNC-1.0)** — see [LICENSE](LICENSE). It supersedes earlier license statements in this README. Third-party components keep their original licenses. Upstream license: https://github.com/the-shop/mitnc
