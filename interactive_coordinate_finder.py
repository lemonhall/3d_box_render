"""
交互式坐标查找工具
帮助用户找到正确的坐标映射
"""
import json
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk, ImageDraw
import numpy as np


class InteractiveCoordinateFinder:
    def __init__(self, root):
        self.root = root
        self.root.title("交互式坐标查找工具")
        self.root.geometry("1000x700")
        
        # 原始数据
        self.bbox_array = [0.04, 0.02, 0.26, 0.08, 0.1, 0.09, 0.45, 0.35, 0.45]
        
        # 当前选择的坐标索引
        self.x_index = tk.IntVar(value=6)
        self.y_index = tk.IntVar(value=7)
        self.w_index = tk.IntVar(value=3)
        self.h_index = tk.IntVar(value=4)
        
        # 缩放因子
        self.scale_factor = tk.DoubleVar(value=1.0)
        
        self.create_widgets()
        self.update_display()
    
    def create_widgets(self):
        # 主框架
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 左侧控制面板
        control_frame = ttk.Frame(main_frame)
        control_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        
        # 右侧图像显示
        image_frame = ttk.Frame(main_frame)
        image_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.create_control_panel(control_frame)
        self.create_image_panel(image_frame)
    
    def create_control_panel(self, parent):
        # 原始数据显示
        data_frame = ttk.LabelFrame(parent, text="原始数据", padding=10)
        data_frame.pack(fill=tk.X, pady=(0, 10))
        
        data_text = "数据: " + str(self.bbox_array)
        ttk.Label(data_frame, text=data_text, wraplength=250).pack()
        
        # 坐标索引选择
        coord_frame = ttk.LabelFrame(parent, text="坐标索引选择", padding=10)
        coord_frame.pack(fill=tk.X, pady=(0, 10))
        
        # X坐标索引
        ttk.Label(coord_frame, text="X坐标索引:").pack(anchor=tk.W)
        x_combo = ttk.Combobox(coord_frame, textvariable=self.x_index, 
                              values=list(range(9)), state="readonly", width=20)
        x_combo.pack(fill=tk.X, pady=(0, 5))
        x_combo.bind('<<ComboboxSelected>>', self.on_selection_change)
        
        # Y坐标索引
        ttk.Label(coord_frame, text="Y坐标索引:").pack(anchor=tk.W)
        y_combo = ttk.Combobox(coord_frame, textvariable=self.y_index, 
                              values=list(range(9)), state="readonly", width=20)
        y_combo.pack(fill=tk.X, pady=(0, 5))
        y_combo.bind('<<ComboboxSelected>>', self.on_selection_change)
        
        # 宽度索引
        ttk.Label(coord_frame, text="宽度索引:").pack(anchor=tk.W)
        w_combo = ttk.Combobox(coord_frame, textvariable=self.w_index, 
                              values=list(range(9)), state="readonly", width=20)
        w_combo.pack(fill=tk.X, pady=(0, 5))
        w_combo.bind('<<ComboboxSelected>>', self.on_selection_change)
        
        # 高度索引
        ttk.Label(coord_frame, text="高度索引:").pack(anchor=tk.W)
        h_combo = ttk.Combobox(coord_frame, textvariable=self.h_index, 
                              values=list(range(9)), state="readonly", width=20)
        h_combo.pack(fill=tk.X, pady=(0, 5))
        h_combo.bind('<<ComboboxSelected>>', self.on_selection_change)
        
        # 缩放因子
        scale_frame = ttk.LabelFrame(parent, text="尺寸调整", padding=10)
        scale_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(scale_frame, text="缩放因子:").pack(anchor=tk.W)
        scale_scale = ttk.Scale(scale_frame, from_=0.5, to=5.0, 
                               variable=self.scale_factor, orient=tk.HORIZONTAL,
                               command=self.on_scale_change)
        scale_scale.pack(fill=tk.X)
        
        self.scale_label = ttk.Label(scale_frame, text="1.0")
        self.scale_label.pack()
        
        # 当前坐标显示
        self.info_frame = ttk.LabelFrame(parent, text="当前坐标", padding=10)
        self.info_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.coord_info_label = ttk.Label(self.info_frame, text="", justify=tk.LEFT)
        self.coord_info_label.pack()
        
        # 生成代码按钮
        ttk.Button(parent, text="生成渲染器代码", 
                  command=self.generate_code).pack(fill=tk.X, pady=(10, 0))
    
    def create_image_panel(self, parent):
        # 图像标签
        self.image_label = ttk.Label(parent, text="坐标预览")
        self.image_label.pack(expand=True)
    
    def on_selection_change(self, event=None):
        self.update_display()
    
    def on_scale_change(self, value):
        self.scale_label.config(text=f"{float(value):.1f}")
        self.update_display()
    
    def update_display(self):
        # 获取当前选择的坐标
        x_idx = self.x_index.get()
        y_idx = self.y_index.get()
        w_idx = self.w_index.get()
        h_idx = self.h_index.get()
        scale = self.scale_factor.get()
        
        x_norm = self.bbox_array[x_idx]
        y_norm = self.bbox_array[y_idx]
        w_norm = self.bbox_array[w_idx] * scale
        h_norm = self.bbox_array[h_idx] * scale
        
        # 更新坐标信息显示
        info_text = f"X: 索引{x_idx} = {x_norm:.3f} ({x_norm*100:.1f}%)\\n"
        info_text += f"Y: 索引{y_idx} = {y_norm:.3f} ({y_norm*100:.1f}%)\\n"
        info_text += f"W: 索引{w_idx} = {w_norm:.3f} ({w_norm*100:.1f}%)\\n"
        info_text += f"H: 索引{h_idx} = {h_norm:.3f} ({h_norm*100:.1f}%)\\n"
        info_text += f"缩放: {scale:.1f}x"
        self.coord_info_label.config(text=info_text)
        
        # 创建预览图像
        self.create_preview_image(x_norm, y_norm, w_norm, h_norm)
    
    def create_preview_image(self, x_norm, y_norm, w_norm, h_norm):
        # 创建预览图像
        img_width, img_height = 600, 400
        image = Image.new('RGB', (img_width, img_height), color=(240, 240, 240))
        draw = ImageDraw.Draw(image)
        
        # 绘制网格
        grid_size = 50
        for x in range(0, img_width, grid_size):
            draw.line([(x, 0), (x, img_height)], fill=(200, 200, 200), width=1)
        for y in range(0, img_height, grid_size):
            draw.line([(0, y), (img_width, y)], fill=(200, 200, 200), width=1)
        
        # 计算盒子位置
        center_x = x_norm * img_width
        center_y = y_norm * img_height
        box_width = w_norm * img_width
        box_height = h_norm * img_height
        
        left = center_x - box_width / 2
        right = center_x + box_width / 2
        top = center_y - box_height / 2
        bottom = center_y + box_height / 2
        
        # 绘制边界框
        draw.rectangle([left, top, right, bottom], outline=(255, 0, 0), width=3)
        # 绘制中心点
        draw.ellipse([center_x-5, center_y-5, center_x+5, center_y+5], fill=(255, 0, 0))
        
        # 添加标签
        draw.text((10, 10), f"中心: ({x_norm:.2f}, {y_norm:.2f})", fill=(0, 0, 0))
        draw.text((10, 30), f"尺寸: {w_norm:.2f} × {h_norm:.2f}", fill=(0, 0, 0))
        
        # 绘制参考位置（水杯应该在的大概位置）
        ref_x = 0.75 * img_width  # 75% 位置
        ref_y = 0.55 * img_height  # 55% 位置
        draw.ellipse([ref_x-8, ref_y-8, ref_x+8, ref_y+8], outline=(0, 255, 0), width=3)
        draw.text((ref_x+10, ref_y-10), "预期位置", fill=(0, 255, 0))
        
        # 转换为Tkinter格式
        self.photo = ImageTk.PhotoImage(image)
        self.image_label.config(image=self.photo, text="")
    
    def generate_code(self):
        """生成渲染器代码"""
        x_idx = self.x_index.get()
        y_idx = self.y_index.get()
        w_idx = self.w_index.get()
        h_idx = self.h_index.get()
        scale = self.scale_factor.get()
        
        code = f'''# 更新renderer.py中的坐标映射代码：
x_norm = bbox_array[{x_idx}]  # {self.bbox_array[x_idx]:.3f}
y_norm = bbox_array[{y_idx}]  # {self.bbox_array[y_idx]:.3f}
w_norm = bbox_array[{w_idx}] * {scale:.1f}  # {self.bbox_array[w_idx]*scale:.3f}
h_norm = bbox_array[{h_idx}] * {scale:.1f}  # {self.bbox_array[h_idx]*scale:.3f}'''
        
        # 显示代码
        code_window = tk.Toplevel(self.root)
        code_window.title("生成的代码")
        code_window.geometry("500x200")
        
        text_widget = tk.Text(code_window, wrap=tk.WORD, font=("Consolas", 10))
        text_widget.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        text_widget.insert(tk.END, code)
        
        # 复制按钮
        def copy_code():
            code_window.clipboard_clear()
            code_window.clipboard_append(code)
            messagebox.showinfo("已复制", "代码已复制到剪贴板")
        
        ttk.Button(code_window, text="复制代码", command=copy_code).pack(pady=5)


def main():
    root = tk.Tk()
    app = InteractiveCoordinateFinder(root)
    root.mainloop()


if __name__ == "__main__":
    main()