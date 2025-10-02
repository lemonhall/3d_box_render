"""
3D盒子计算模块
处理3D坐标变换和投影计算
"""
import numpy as np


class Box3D:
    def __init__(self, x, y, z, width, height, depth, roll, pitch, yaw):
        """
        初始化3D盒子
        
        Args:
            x, y, z: 盒子中心坐标
            width, height, depth: 盒子尺寸
            roll, pitch, yaw: 旋转角度（弧度）
        """
        self.center = np.array([x, y, z])
        self.size = np.array([width, height, depth])
        self.rotation = np.array([roll, pitch, yaw])
        
    def get_corners(self):
        """
        获取3D盒子的8个顶点坐标
        
        Returns:
            numpy.ndarray: 8x3的数组，每行代表一个顶点的(x,y,z)坐标
        """
        # 定义盒子的8个顶点（相对于中心点）
        w, h, d = self.size / 2
        corners = np.array([
            [-w, -h, -d],  # 0: 左下后
            [+w, -h, -d],  # 1: 右下后
            [+w, +h, -d],  # 2: 右上后
            [-w, +h, -d],  # 3: 左上后
            [-w, -h, +d],  # 4: 左下前
            [+w, -h, +d],  # 5: 右下前
            [+w, +h, +d],  # 6: 右上前
            [-w, +h, +d],  # 7: 左上前
        ])
        
        # 应用旋转
        rotation_matrix = self._get_rotation_matrix()
        rotated_corners = corners @ rotation_matrix.T
        
        # 平移到最终位置
        final_corners = rotated_corners + self.center
        
        return final_corners
    
    def _get_rotation_matrix(self):
        """
        根据roll, pitch, yaw角度计算旋转矩阵
        
        Returns:
            numpy.ndarray: 3x3旋转矩阵
        """
        roll, pitch, yaw = self.rotation
        
        # Roll rotation (绕X轴)
        R_x = np.array([
            [1, 0, 0],
            [0, np.cos(roll), -np.sin(roll)],
            [0, np.sin(roll), np.cos(roll)]
        ])
        
        # Pitch rotation (绕Y轴)
        R_y = np.array([
            [np.cos(pitch), 0, np.sin(pitch)],
            [0, 1, 0],
            [-np.sin(pitch), 0, np.cos(pitch)]
        ])
        
        # Yaw rotation (绕Z轴)
        R_z = np.array([
            [np.cos(yaw), -np.sin(yaw), 0],
            [np.sin(yaw), np.cos(yaw), 0],
            [0, 0, 1]
        ])
        
        # 组合旋转矩阵 (按照ZYX顺序)
        return R_z @ R_y @ R_x
    
    def get_edges(self):
        """
        获取3D盒子的边线连接关系
        
        Returns:
            list: 边线的顶点索引对列表
        """
        edges = [
            # 后面的4条边
            (0, 1), (1, 2), (2, 3), (3, 0),
            # 前面的4条边
            (4, 5), (5, 6), (6, 7), (7, 4),
            # 连接前后面的4条边
            (0, 4), (1, 5), (2, 6), (3, 7)
        ]
        return edges


class CameraProjection:
    def __init__(self, image_width, image_height, focal_length=None):
        """
        相机投影模型
        
        Args:
            image_width: 图像宽度
            image_height: 图像高度
            focal_length: 焦距，如果为None则使用默认值
        """
        self.image_width = image_width
        self.image_height = image_height
        
        # 使用更合理的焦距计算
        if focal_length is None:
            # 使用图像宽度作为焦距，这样能更好地控制投影效果
            self.focal_length = image_width * 0.8
        else:
            self.focal_length = focal_length
        
        # 图像中心点
        self.cx = image_width / 2
        self.cy = image_height / 2
    
    def project_3d_to_2d(self, points_3d):
        """
        将3D点投影到2D图像平面
        
        Args:
            points_3d: Nx3的数组，每行代表一个3D点的(x,y,z)坐标
            
        Returns:
            numpy.ndarray: Nx2的数组，每行代表投影后的(u,v)像素坐标
        """
        # 重新设计投影系统
        # 输入坐标系：按照JSON中的说明，X向右，Y向下，Z向前
        # 输入的坐标是正则化的相对坐标（0.0-1.0范围）
        
        x, y, z = points_3d[:, 0], points_3d[:, 1], points_3d[:, 2]
        
        # 确保Z值为正，如果为0或负数，设置为小的正值
        z = np.where(z <= 0, 0.1, z)
        
        # 将正则化坐标转换为像素坐标
        # X: 0.0 -> 图像左边, 1.0 -> 图像右边
        # Y: 0.0 -> 图像上边, 1.0 -> 图像下边
        # Z: 深度值，用于透视效果
        
        # 简化的透视投影：距离越远，物体看起来越小
        scale_factor = 1.0 / z  # 距离越远，缩放因子越小
        
        # 将相对坐标转为像素坐标
        u = x * self.image_width * scale_factor
        v = y * self.image_height * scale_factor
        
        return np.column_stack((u, v))
    
    def is_point_visible(self, point_3d):
        """
        判断3D点是否在相机视野内
        
        Args:
            point_3d: 3D点坐标 [x, y, z]
            
        Returns:
            bool: 是否可见
        """
        x, y, z = point_3d
        
        # 检查是否在相机前方
        if z <= 0:
            return False
        
        # 投影到2D
        u = self.focal_length * x / z + self.cx
        v = self.focal_length * y / z + self.cy
        
        # 检查是否在图像范围内
        return 0 <= u < self.image_width and 0 <= v < self.image_height