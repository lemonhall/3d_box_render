"""
图像渲染模块
在图片上绘制3D盒子
"""
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from box_3d import Box3D, CameraProjection


class Box3DRenderer:
    def __init__(self):
        """初始化渲染器"""
        self.colors = {
            'box': (0, 255, 0),      # 绿色盒子边框
            'center': (255, 0, 0),   # 红色中心点
            'text': (255, 255, 0),   # 黄色文字
            'axes': {
                'x': (255, 0, 0),    # X轴红色
                'y': (0, 255, 0),    # Y轴绿色
                'z': (0, 0, 255)     # Z轴蓝色
            }
        }
        self.line_thickness = 2
        self.point_radius = 5
    
    def render_box_on_image(self, image, box_data, cam_params=None, show_axes=True, show_info=True):
        """
        在图像上渲染3D盒子（基于官方实现）
        
        Args:
            image: PIL.Image对象或numpy数组
            box_data: 包含3D盒子信息的字典
            cam_params: 相机参数字典 {'fx': fx, 'fy': fy, 'cx': cx, 'cy': cy}
            show_axes: 是否显示坐标轴
            show_info: 是否显示文字信息
            
        Returns:
            PIL.Image: 渲染后的图像
        """
        # 转换为numpy数组处理
        if isinstance(image, Image.Image):
            img_array = np.array(image)
        else:
            img_array = image.copy()
        
        # 确保图像是3通道RGB格式
        if len(img_array.shape) == 3 and img_array.shape[2] == 3:
            # RGB格式，转换为BGR用于OpenCV
            img_bgr = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
        else:
            img_bgr = img_array
        
        height, width = img_bgr.shape[:2]
        
        # 如果没有提供相机参数，生成默认参数（FOV=60度）
        if cam_params is None:
            fov = 60
            fx = round(width / (2 * np.tan(np.deg2rad(fov) / 2)), 2)
            fy = round(height / (2 * np.tan(np.deg2rad(fov) / 2)), 2)
            cx = round(width / 2, 2)
            cy = round(height / 2, 2)
            cam_params = {'fx': fx, 'fy': fy, 'cx': cx, 'cy': cy}
        
        # 解析bbox_3d数据
        if isinstance(box_data.get('bbox_3d'), list):
            bbox_array = box_data['bbox_3d']
        elif isinstance(box_data.get('bbox_3d'), dict):
            # 转换字典格式为数组格式
            bbox_3d = box_data['bbox_3d']
            bbox_array = [
                bbox_3d['x'], bbox_3d['y'], bbox_3d['z'],
                bbox_3d['width'], bbox_3d['height'], bbox_3d['depth'],
                bbox_3d['pitch'], bbox_3d['yaw'], bbox_3d['roll']
            ]
        else:
            raise ValueError("无效的bbox_3d格式")
        
        if len(bbox_array) < 9:
            raise ValueError(f"bbox_3d数组长度不足，需要9个元素，实际获得{len(bbox_array)}个")
        
        # 按照官方格式解析：[x, y, z, x_size, y_size, z_size, pitch, yaw, roll]
        # 注意：这里的坐标是相机坐标系中的米制坐标，不是归一化坐标
        x, y, z = bbox_array[0], bbox_array[1], bbox_array[2]
        x_size, y_size, z_size = bbox_array[3], bbox_array[4], bbox_array[5]
        pitch, yaw, roll = bbox_array[6], bbox_array[7], bbox_array[8]
        
        # 关键：角度需要乘以180转换为度数（官方实现的处理方式）
        pitch_deg = pitch * 180
        yaw_deg = yaw * 180
        roll_deg = roll * 180
        
        # 使用官方的convert_3dbbox函数逻辑
        img_corners = self._convert_3dbbox_official(
            [x, y, z, x_size, y_size, z_size, pitch_deg, yaw_deg, roll_deg],
            cam_params
        )
        
        # 绘制3D盒子
        if len(img_corners) >= 8:
            self._draw_box_edges_official(img_bgr, img_corners)
            
            # 绘制中心点
            if len(img_corners) > 0:
                center_2d = img_corners[0]  # 使用第一个角点附近作为标记
                cv2.circle(img_bgr, tuple(map(int, center_2d)), 
                          self.point_radius, self.colors['center'], -1)
        
        # 转换回RGB格式
        img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
        result_image = Image.fromarray(img_rgb)
        
        # 添加文字信息
        if show_info:
            result_image = self._add_text_info(result_image, box_data)
        
        return result_image
    
    def _convert_3dbbox_official(self, bbox_data, cam_params):
        """
        官方的3D边界框转换函数
        bbox_data: [x, y, z, x_size, y_size, z_size, pitch, yaw, roll] (角度已经是度数)
        """
        import math
        
        x, y, z, x_size, y_size, z_size, pitch, yaw, roll = bbox_data
        hx, hy, hz = x_size / 2, y_size / 2, z_size / 2
        
        # 定义8个局部坐标系角点
        local_corners = [
            [ hx,  hy,  hz],
            [ hx,  hy, -hz],
            [ hx, -hy,  hz],
            [ hx, -hy, -hz],
            [-hx,  hy,  hz],
            [-hx,  hy, -hz],
            [-hx, -hy,  hz],
            [-hx, -hy, -hz]
        ]
        
        def rotate_xyz(_point, _pitch, _yaw, _roll):
            """官方的旋转函数"""
            x0, y0, z0 = _point
            # 绕X轴旋转 (pitch)
            x1 = x0
            y1 = y0 * math.cos(_pitch) - z0 * math.sin(_pitch)
            z1 = y0 * math.sin(_pitch) + z0 * math.cos(_pitch)
            
            # 绕Y轴旋转 (yaw)
            x2 = x1 * math.cos(_yaw) + z1 * math.sin(_yaw)
            y2 = y1
            z2 = -x1 * math.sin(_yaw) + z1 * math.cos(_yaw)
            
            # 绕Z轴旋转 (roll)
            x3 = x2 * math.cos(_roll) - y2 * math.sin(_roll)
            y3 = x2 * math.sin(_roll) + y2 * math.cos(_roll)
            z3 = z2
            
            return [x3, y3, z3]
        
        # 转换角度为弧度
        pitch_rad = math.radians(pitch)
        yaw_rad = math.radians(yaw)
        roll_rad = math.radians(roll)
        
        # 计算投影到2D的角点
        img_corners = []
        for corner in local_corners:
            # 旋转
            rotated = rotate_xyz(corner, pitch_rad, yaw_rad, roll_rad)
            # 平移到世界坐标
            X, Y, Z = rotated[0] + x, rotated[1] + y, rotated[2] + z
            # 透视投影到2D
            if Z > 0:  # 只处理在相机前方的点
                x_2d = cam_params['fx'] * (X / Z) + cam_params['cx']
                y_2d = cam_params['fy'] * (Y / Z) + cam_params['cy']
                img_corners.append([x_2d, y_2d])
        
        return img_corners
    
    def _draw_box_edges_official(self, img, corners_2d):
        """使用官方的边定义绘制盒子"""
        # 官方的边定义
        edges = [
            [0,1], [2,3], [4,5], [6,7],  # 平行边
            [0,2], [1,3], [4,6], [5,7],  # 平行边
            [0,4], [1,5], [2,6], [3,7]   # 连接边
        ]
        
        for start, end in edges:
            if start < len(corners_2d) and end < len(corners_2d):
                try:
                    pt1 = tuple(map(int, corners_2d[start]))
                    pt2 = tuple(map(int, corners_2d[end]))
                    cv2.line(img, pt1, pt2, self.colors['box'], self.line_thickness)
                except:
                    continue
    
    def _draw_box_edges(self, img, corners_2d, edges):
        """绘制盒子的边线"""
        for edge in edges:
            pt1 = tuple(map(int, corners_2d[edge[0]]))
            pt2 = tuple(map(int, corners_2d[edge[1]]))
            
            # 检查点是否在图像范围内
            if self._is_point_in_image(pt1, img) and self._is_point_in_image(pt2, img):
                cv2.line(img, pt1, pt2, self.colors['box'], self.line_thickness)
    
    def _draw_center_point(self, img, center_2d):
        """绘制中心点"""
        center_pt = tuple(map(int, center_2d))
        if self._is_point_in_image(center_pt, img):
            cv2.circle(img, center_pt, self.point_radius, self.colors['center'], -1)
    
    def _draw_coordinate_axes(self, img, box, projection):
        """绘制坐标轴"""
        # 坐标轴长度（相对于盒子尺寸）
        axis_length = max(box.size) * 0.8
        
        # 定义三个坐标轴方向
        axes_3d = np.array([
            [axis_length, 0, 0],  # X轴（向右）
            [0, axis_length, 0],  # Y轴（向下） 
            [0, 0, axis_length]   # Z轴（向前）
        ])
        
        # 应用相同的旋转变换
        rotation_matrix = box._get_rotation_matrix()
        rotated_axes = axes_3d @ rotation_matrix.T
        
        # 从盒子中心开始的坐标轴端点
        axis_endpoints = rotated_axes + box.center
        
        # 投影到2D
        center_2d = projection.project_3d_to_2d(box.center.reshape(1, -1))[0]
        endpoints_2d = projection.project_3d_to_2d(axis_endpoints)
        
        # 绘制坐标轴
        axis_names = ['x', 'y', 'z']
        axis_labels = ['X', 'Y', 'Z']
        
        for i, (name, label) in enumerate(zip(axis_names, axis_labels)):
            start_pt = tuple(map(int, center_2d))
            end_pt = tuple(map(int, endpoints_2d[i]))
            
            # 检查点是否在合理范围内
            if (0 <= start_pt[0] < img.shape[1] and 0 <= start_pt[1] < img.shape[0] and
                0 <= end_pt[0] < img.shape[1] and 0 <= end_pt[1] < img.shape[0]):
                
                # 绘制箭头线
                cv2.arrowedLine(img, start_pt, end_pt, 
                              self.colors['axes'][name], self.line_thickness, tipLength=0.3)
                
                # 添加轴标签（距离端点稍远一点）
                label_offset = 15
                direction = np.array(end_pt) - np.array(start_pt)
                if np.linalg.norm(direction) > 0:
                    direction = direction / np.linalg.norm(direction)
                    label_pos = tuple(map(int, np.array(end_pt) + direction * label_offset))
                    
                    if (0 <= label_pos[0] < img.shape[1] and 0 <= label_pos[1] < img.shape[0]):
                        cv2.putText(img, label, label_pos, cv2.FONT_HERSHEY_SIMPLEX, 
                                   0.7, self.colors['axes'][name], 2)
    
    def _draw_coordinate_axes_simple(self, img, box):
        """绘制简化的坐标轴（不使用投影）"""
        # 坐标轴长度
        axis_length = max(box.size) * 0.6
        
        # 从中心点开始的坐标轴端点（在X-Y平面上）
        center_x, center_y = int(box.center[0]), int(box.center[1])
        
        # X轴（向右，红色）
        x_end = (int(center_x + axis_length), center_y)
        if self._is_point_in_image((center_x, center_y), img) and self._is_point_in_image(x_end, img):
            cv2.arrowedLine(img, (center_x, center_y), x_end, 
                          self.colors['axes']['x'], self.line_thickness, tipLength=0.3)
            cv2.putText(img, 'X', (x_end[0] + 10, x_end[1]), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.7, self.colors['axes']['x'], 2)
        
        # Y轴（向下，绿色） 
        y_end = (center_x, int(center_y + axis_length))
        if self._is_point_in_image((center_x, center_y), img) and self._is_point_in_image(y_end, img):
            cv2.arrowedLine(img, (center_x, center_y), y_end, 
                          self.colors['axes']['y'], self.line_thickness, tipLength=0.3)
            cv2.putText(img, 'Y', (y_end[0], y_end[1] + 20), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.7, self.colors['axes']['y'], 2)
        
        # Z轴（向右上对角线模拟深度，蓝色）
        z_end = (int(center_x + axis_length * 0.7), int(center_y - axis_length * 0.7))
        if self._is_point_in_image((center_x, center_y), img) and self._is_point_in_image(z_end, img):
            cv2.arrowedLine(img, (center_x, center_y), z_end, 
                          self.colors['axes']['z'], self.line_thickness, tipLength=0.3)
            cv2.putText(img, 'Z', (z_end[0] + 10, z_end[1] - 10), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.7, self.colors['axes']['z'], 2)
    
    def _is_point_in_image(self, point, img):
        """检查点是否在图像范围内"""
        x, y = point
        height, width = img.shape[:2]
        return 0 <= x < width and 0 <= y < height
    
    def _add_text_info(self, image, box_data):
        """添加文字信息"""
        draw = ImageDraw.Draw(image)
        
        # 尝试使用系统字体，如果失败则使用默认字体
        try:
            font = ImageFont.truetype("arial.ttf", 16)
        except:
            font = ImageFont.load_default()
        
        # 准备显示的信息 - 支持两种格式
        category = box_data.get('category', box_data.get('label', '未知'))
        
        if 'bbox_3d' in box_data and isinstance(box_data['bbox_3d'], list):
            # 新格式：数组
            bbox_array = box_data['bbox_3d']
            info_lines = [
                f"类别: {category}",
                f"中心: ({bbox_array[0]:.3f}, {bbox_array[1]:.3f}, {bbox_array[2]:.3f})",
                f"尺寸: {bbox_array[3]:.3f} × {bbox_array[4]:.3f} × {bbox_array[5]:.3f}",
                f"旋转: R={bbox_array[6]:.2f}, P={bbox_array[7]:.2f}, Y={bbox_array[8]:.2f}",
            ]
        else:
            # 旧格式：对象
            bbox_3d = box_data['bbox_3d']
            info_lines = [
                f"类别: {category}",
                f"中心: ({bbox_3d['x']:.3f}, {bbox_3d['y']:.3f}, {bbox_3d['z']:.3f})",
                f"尺寸: {bbox_3d['width']:.3f} × {bbox_3d['height']:.3f} × {bbox_3d['depth']:.3f}",
                f"旋转: R={bbox_3d['roll']:.2f}, P={bbox_3d['pitch']:.2f}, Y={bbox_3d['yaw']:.2f}",
            ]
        
        # 在图像左上角绘制信息
        y_offset = 10
        for line in info_lines:
            # 绘制文字背景
            bbox = draw.textbbox((10, y_offset), line, font=font)
            draw.rectangle(bbox, fill=(0, 0, 0, 128))
            
            # 绘制文字
            draw.text((10, y_offset), line, fill=self.colors['text'], font=font)
            y_offset += 25
        
        return image
    
    def create_demo_image_with_box(self, width=800, height=600):
        """
        创建一个带有示例3D盒子的演示图像
        
        Args:
            width: 图像宽度
            height: 图像高度
            
        Returns:
            PIL.Image: 演示图像
        """
        # 创建一个简单的背景图像
        img = Image.new('RGB', (width, height), color=(50, 50, 50))
        draw = ImageDraw.Draw(img)
        
        # 绘制一些背景网格
        grid_size = 50
        for x in range(0, width, grid_size):
            draw.line([(x, 0), (x, height)], fill=(80, 80, 80), width=1)
        for y in range(0, height, grid_size):
            draw.line([(0, y), (width, y)], fill=(80, 80, 80), width=1)
        
        return img


def render_3d_box_official(image_array, bbox_data, cam_params):
    """
    基于官方实现的3D边界框渲染器
    
    Args:
        image_array: 输入图像的numpy数组 (BGR格式)
        bbox_data: 边界框数据字典，格式: {"bbox_3d": [x, y, z, x_size, y_size, z_size, pitch, yaw, roll], "label": "标签"}
        cam_params: 相机参数字典 {'fx': fx, 'fy': fy, 'cx': cx, 'cy': cy}
    
    Returns:
        渲染后的图像数组 (BGR格式)
    """
    import math
    
    # 处理输入数据
    if isinstance(bbox_data, dict) and 'bbox_3d' in bbox_data:
        bbox_3d = bbox_data['bbox_3d']
        label = bbox_data.get('label', '')
    else:
        bbox_3d = bbox_data
        label = ''
    
    if len(bbox_3d) < 9:
        print(f"Warning: bbox_3d长度不足，需要9个元素，实际获得{len(bbox_3d)}个")
        return image_array
    
    # 按照官方格式解析：[x, y, z, x_size, y_size, z_size, pitch, yaw, roll]
    # 注意：这是相机坐标系中的米制坐标，不是归一化坐标！
    x, y, z, x_size, y_size, z_size, pitch, yaw, roll = bbox_3d
    
    # 如果深度太小，会导致框框太大（离相机太近）
    # 可以通过增大深度值来让框框看起来更合理
    # 根据实际效果调整这个缩放因子
    depth_scale = 1.1  # 让物体看起来更远一些
    z = z * depth_scale
    
    # 关键点：角度需要乘以180转换为度数（这是官方实现的处理方式）
    pitch_deg = pitch * 180
    yaw_deg = yaw * 180
    roll_deg = roll * 180
    
    print(f"[调试] bbox_3d原始数据: {bbox_3d}")
    print(f"[调试] 中心坐标(米): x={x}, y={y}, z={z} (深度已缩放 x{depth_scale})")
    print(f"[调试] 尺寸(米): x_size={x_size}, y_size={y_size}, z_size={z_size}")
    print(f"[调试] 旋转角度(度): pitch={pitch_deg:.2f}°, yaw={yaw_deg:.2f}°, roll={roll_deg:.2f}°")
    
    # 计算3D边界框的8个局部坐标系角点
    hx, hy, hz = x_size / 2, y_size / 2, z_size / 2
    local_corners = [
        [ hx,  hy,  hz],
        [ hx,  hy, -hz],
        [ hx, -hy,  hz],
        [ hx, -hy, -hz],
        [-hx,  hy,  hz],
        [-hx,  hy, -hz],
        [-hx, -hy,  hz],
        [-hx, -hy, -hz]
    ]
    
    def rotate_xyz(point, pitch_rad, yaw_rad, roll_rad):
        """官方的旋转函数：依次进行pitch(X轴)、yaw(Y轴)、roll(Z轴)旋转"""
        x0, y0, z0 = point
        
        # 绕X轴旋转 (pitch)
        x1 = x0
        y1 = y0 * math.cos(pitch_rad) - z0 * math.sin(pitch_rad)
        z1 = y0 * math.sin(pitch_rad) + z0 * math.cos(pitch_rad)
        
        # 绕Y轴旋转 (yaw)
        x2 = x1 * math.cos(yaw_rad) + z1 * math.sin(yaw_rad)
        y2 = y1
        z2 = -x1 * math.sin(yaw_rad) + z1 * math.cos(yaw_rad)
        
        # 绕Z轴旋转 (roll)
        x3 = x2 * math.cos(roll_rad) - y2 * math.sin(roll_rad)
        y3 = x2 * math.sin(roll_rad) + y2 * math.cos(roll_rad)
        z3 = z2
        
        return [x3, y3, z3]
    
    # 将角度转换为弧度
    pitch_rad = math.radians(pitch_deg)
    yaw_rad = math.radians(yaw_deg)
    roll_rad = math.radians(roll_deg)
    
    # 计算投影到2D的角点
    img_corners = []
    for corner in local_corners:
        # 1. 旋转角点
        rotated = rotate_xyz(corner, pitch_rad, yaw_rad, roll_rad)
        
        # 2. 平移到世界坐标（相机坐标系）
        X, Y, Z = rotated[0] + x, rotated[1] + y, rotated[2] + z
        
        # 3. 透视投影到2D图像坐标
        if Z > 0:  # 只处理在相机前方的点
            x_2d = cam_params['fx'] * (X / Z) + cam_params['cx']
            y_2d = cam_params['fy'] * (Y / Z) + cam_params['cy']
            img_corners.append([int(x_2d), int(y_2d)])
    
    print(f"[调试] 成功投影的角点数量: {len(img_corners)}/8")
    
    # 绘制3D边界框
    result_image = image_array.copy()
    if len(img_corners) >= 8:
        # 定义边界框的12条边（官方定义）
        edges = [
            [0,1], [2,3], [4,5], [6,7],  # 平行边组1
            [0,2], [1,3], [4,6], [5,7],  # 平行边组2
            [0,4], [1,5], [2,6], [3,7]   # 连接边
        ]
        
        # 绿色边框
        color = (0, 255, 0)  # BGR格式
        thickness = 2
        
        # 绘制所有边
        for start, end in edges:
            if start < len(img_corners) and end < len(img_corners):
                pt1 = tuple(img_corners[start])
                pt2 = tuple(img_corners[end])
                cv2.line(result_image, pt1, pt2, color, thickness)
        
        # 绘制标签
        if label and len(img_corners) > 0:
            # 在第一个角点附近绘制标签
            text_pos = tuple(img_corners[0])
            cv2.putText(result_image, label, text_pos, 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
        
        print(f"[调试] 3D边界框绘制完成")
    else:
        print(f"[警告] 角点数量不足({len(img_corners)}/8)，无法绘制完整边界框")
    
    return result_image


def render_3d_box(image_array, bbox_data, camera_projection):
    """
    在图像上渲染3D边界框
    
    Args:
        image_array: 输入图像的numpy数组
        bbox_data: 边界框数据 (字典格式 {"bbox_3d": [...], "label": "..."} 或列表格式)
        camera_projection: CameraProjection实例
    
    Returns:
        渲染后的图像数组
    """
    # 处理输入数据
    if isinstance(bbox_data, dict) and 'bbox_3d' in bbox_data:
        bbox_array = bbox_data['bbox_3d']
        label = bbox_data.get('label', '')
    else:
        bbox_array = bbox_data
        label = ''
    
    if len(bbox_array) < 9:
        print(f"Warning: bbox_array长度不足，需要9个元素，实际获得{len(bbox_array)}个")
        return image_array
    
    # 修正后的坐标映射 - 基于调试结果
    x_norm = bbox_array[7]  # 0.35 -> 35%
    y_norm = bbox_array[6]  # 0.45 -> 45% 
    w_norm = bbox_array[3] * 2  # 放大尺寸
    h_norm = bbox_array[4] * 2
    d_norm = bbox_array[5]
    # 角度保持原样
    roll = bbox_array[0]
    pitch = bbox_array[1] 
    yaw = bbox_array[2]
    
    # 转换为像素坐标（归一化坐标系）
    height, width = image_array.shape[:2]
    x_pixel = x_norm * width
    y_pixel = y_norm * height
    w_pixel = w_norm * width
    h_pixel = h_norm * height
    
    # 创建Box3D对象（假设深度为宽度的一半）
    depth_pixel = w_pixel * 0.5
    
    box_3d = Box3D(
        center=(x_pixel, y_pixel, depth_pixel),
        size=(w_pixel, h_pixel, depth_pixel),
        rotation=(roll, pitch, yaw)
    )
    
    # 投影并绘制
    corners_2d = camera_projection.project_box(box_3d)
    
    if corners_2d is None:
        print("Warning: 无法投影3D边界框")
        return image_array
    
    # 绘制边界框
    result_image = draw_3d_box(image_array.copy(), corners_2d, label)
    return result_image


def draw_3d_box(image, corners_2d, label=""):
    """
    在图像上绘制3D边界框
    
    Args:
        image: OpenCV图像数组
        corners_2d: 2D角点列表 [[x1,y1], [x2,y2], ...]
        label: 标签文本
        
    Returns:
        绘制后的图像
    """
    if len(corners_2d) < 8:
        print(f"Warning: 角点数量不足，需要8个角点，实际获得{len(corners_2d)}个")
        return image
    
    # 定义边的连接关系（立方体的12条边）
    edges = [
        [0, 1], [2, 3], [4, 5], [6, 7],  # 4条平行于Z轴的边
        [0, 2], [1, 3], [4, 6], [5, 7],  # 4条平行于Y轴的边
        [0, 4], [1, 5], [2, 6], [3, 7]   # 4条平行于X轴的边
    ]
    
    # 随机颜色
    color = (0, 255, 0)  # 绿色
    thickness = 2
    
    # 绘制所有边
    for edge in edges:
        pt1 = tuple(map(int, corners_2d[edge[0]]))
        pt2 = tuple(map(int, corners_2d[edge[1]]))
        cv2.line(image, pt1, pt2, color, thickness)
    
    # 绘制标签
    if label:
        text_pos = tuple(map(int, corners_2d[0]))
        cv2.putText(image, label, text_pos, cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
    
    return image