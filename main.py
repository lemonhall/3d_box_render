"""
3D盒子渲染器 - 主应用程序
使用Tkinter界面加载图片和JSON，渲染3D盒子
"""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import json
from PIL import Image, ImageTk
import os
import numpy as np
import math
from renderer import Box3DRenderer, render_3d_box_official


class Box3DRenderApp:
    def __init__(self, root):
        """初始化应用程序"""
        self.root = root
        self.root.title("3D盒子渲染器")
        self.root.geometry("1200x800")
        
        # 初始化变量
        self.current_image = None
        self.current_image_path = None
        self.renderer = Box3DRenderer()
        
        # 创建界面
        self.create_widgets()
        
        # 加载示例数据
        self.load_example_data()
    
    def create_widgets(self):
        """创建界面组件"""
        # 主框架
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 左侧控制面板
        control_frame = ttk.Frame(main_frame)
        control_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        
        # 右侧图像显示区域
        image_frame = ttk.Frame(main_frame)
        image_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.create_control_panel(control_frame)
        self.create_image_panel(image_frame)
    
    def create_control_panel(self, parent):
        """创建左侧控制面板"""
        # 文件加载区域
        file_frame = ttk.LabelFrame(parent, text="文件加载", padding=10)
        file_frame.pack(fill=tk.X, pady=(0, 10))
        
        # 图片加载
        ttk.Button(file_frame, text="加载图片", 
                  command=self.load_image).pack(fill=tk.X, pady=(0, 5))
        
        self.image_path_label = ttk.Label(file_frame, text="未选择图片", 
                                         foreground="gray")
        self.image_path_label.pack(fill=tk.X, pady=(0, 10))
        
        # JSON输入区域
        json_frame = ttk.LabelFrame(parent, text="3D盒子JSON数据", padding=10)
        json_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # JSON文本框
        self.json_text = scrolledtext.ScrolledText(json_frame, height=15, width=40)
        self.json_text.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # JSON按钮框
        json_button_frame = ttk.Frame(json_frame)
        json_button_frame.pack(fill=tk.X)
        
        ttk.Button(json_button_frame, text="加载JSON文件", 
                  command=self.load_json_file).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(json_button_frame, text="重置示例", 
                  command=self.load_example_data).pack(side=tk.LEFT)
        
        # 渲染选项
        option_frame = ttk.LabelFrame(parent, text="渲染选项", padding=10)
        option_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.show_axes_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(option_frame, text="显示坐标轴", 
                       variable=self.show_axes_var).pack(anchor=tk.W)
        
        self.show_info_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(option_frame, text="显示信息文字", 
                       variable=self.show_info_var).pack(anchor=tk.W)
        
        # 渲染按钮
        ttk.Button(option_frame, text="渲染3D盒子", 
                  command=self.render_box, 
                  style="Accent.TButton").pack(fill=tk.X, pady=(10, 0))
        
        # 保存按钮
        ttk.Button(option_frame, text="保存结果图片", 
                  command=self.save_result).pack(fill=tk.X, pady=(5, 0))
    
    def create_image_panel(self, parent):
        """创建右侧图像显示面板"""
        # 图像标签框
        image_label_frame = ttk.LabelFrame(parent, text="图像显示", padding=10)
        image_label_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建可滚动的画布
        canvas_frame = ttk.Frame(image_label_frame)
        canvas_frame.pack(fill=tk.BOTH, expand=True)
        
        # 画布和滚动条
        self.canvas = tk.Canvas(canvas_frame, bg="white")
        v_scrollbar = ttk.Scrollbar(canvas_frame, orient=tk.VERTICAL, command=self.canvas.yview)
        h_scrollbar = ttk.Scrollbar(canvas_frame, orient=tk.HORIZONTAL, command=self.canvas.xview)
        
        self.canvas.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # 布局滚动条和画布
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # 图像显示标签
        self.image_label = ttk.Label(self.canvas, text="请加载图片", 
                                    anchor=tk.CENTER, background="white")
        self.canvas_window = self.canvas.create_window(0, 0, anchor=tk.NW, window=self.image_label)
        
        # 绑定鼠标滚轮事件
        self.canvas.bind("<MouseWheel>", self._on_mousewheel)
        self.canvas.bind("<Button-4>", self._on_mousewheel)
        self.canvas.bind("<Button-5>", self._on_mousewheel)
    
    def _on_mousewheel(self, event):
        """处理鼠标滚轮事件"""
        if event.delta:
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        elif event.num == 4:
            self.canvas.yview_scroll(-1, "units")
        elif event.num == 5:
            self.canvas.yview_scroll(1, "units")
    
    def load_image(self):
        """加载图片文件"""
        file_path = filedialog.askopenfilename(
            title="选择图片文件",
            filetypes=[
                ("图片文件", "*.jpg *.jpeg *.png *.bmp *.gif *.tiff"),
                ("所有文件", "*.*")
            ]
        )
        
        if file_path:
            try:
                self.current_image = Image.open(file_path)
                self.current_image_path = file_path
                self.display_image(self.current_image)
                
                # 更新文件路径显示
                filename = os.path.basename(file_path)
                self.image_path_label.config(text=f"已加载: {filename}", foreground="green")
                
            except Exception as e:
                messagebox.showerror("错误", f"无法加载图片: {str(e)}")
    
    def load_json_file(self):
        """加载JSON文件"""
        file_path = filedialog.askopenfilename(
            title="选择JSON文件",
            filetypes=[
                ("JSON文件", "*.json"),
                ("所有文件", "*.*")
            ]
        )
        
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    json_data = json.load(f)
                
                # 将JSON数据填入文本框
                self.json_text.delete(1.0, tk.END)
                self.json_text.insert(1.0, json.dumps(json_data, indent=2, ensure_ascii=False))
                
            except Exception as e:
                messagebox.showerror("错误", f"无法加载JSON文件: {str(e)}")
    
    def load_example_data(self):
        """加载示例数据"""
        # 支持两种格式的示例数据
        example_data_new = {
            "bbox_3d": [0.04, 0.02, 0.26, 0.08, 0.1, 0.09, 0.45, 0.35, 0.45], 
            "label": "粉色水杯"
        }
        
        self.json_text.delete(1.0, tk.END)
        self.json_text.insert(1.0, json.dumps(example_data_new, indent=2, ensure_ascii=False))
        
        # 如果没有加载图片，创建一个演示图片
        if self.current_image is None:
            self.current_image = self.renderer.create_demo_image_with_box()
            self.display_image(self.current_image)
            self.image_path_label.config(text="演示图片（请加载真实图片）", foreground="blue")
    
    def generate_camera_params(self, image, fx=None, fy=None, cx=None, cy=None, fov=60):
        """
        生成相机参数（基于官方实现）
        
        Args:
            image: PIL.Image对象
            fx, fy: 焦距（像素）
            cx, cy: 主点坐标（像素）
            fov: 视场角（度）
        
        Returns:
            dict: 相机参数 {'fx': fx, 'fy': fy, 'cx': cx, 'cy': cy}
        """
        w, h = image.size
        
        # TODO: 尝试从图片EXIF数据中获取真实相机参数
        # 这里可以添加EXIF解析逻辑
        
        # 生成伪相机参数（如果未提供）
        if fx is None or fy is None:
            fx = round(w / (2 * np.tan(np.deg2rad(fov) / 2)), 2)
            fy = round(h / (2 * np.tan(np.deg2rad(fov) / 2)), 2)
        
        if cx is None or cy is None:
            cx = round(w / 2, 2)
            cy = round(h / 2, 2)
        
        cam_params = {'fx': fx, 'fy': fy, 'cx': cx, 'cy': cy}
        
        # 输出调试信息到控制台
        print(f"[调试] 相机参数生成：")
        print(f"  图片尺寸: {w} x {h}")
        print(f"  视场角(FOV): {fov}°")
        print(f"  焦距: fx={fx}, fy={fy}")
        print(f"  主点: cx={cx}, cy={cy}")
        
        return cam_params
    
    def display_image(self, image):
        """在界面上显示图片"""
        # 计算合适的显示尺寸
        display_image = self.resize_image_for_display(image)
        
        # 转换为Tkinter可用的格式
        self.photo = ImageTk.PhotoImage(display_image)
        
        # 更新标签
        self.image_label.config(image=self.photo, text="")
        
        # 更新画布滚动区域
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        
        # 调整画布窗口大小
        self.canvas.itemconfig(self.canvas_window, width=display_image.width, height=display_image.height)
    
    def resize_image_for_display(self, image, max_width=800, max_height=600):
        """调整图片大小以适合显示"""
        width, height = image.size
        
        # 计算缩放比例
        scale_w = max_width / width
        scale_h = max_height / height
        scale = min(scale_w, scale_h, 1.0)  # 不放大图片
        
        if scale < 1.0:
            new_width = int(width * scale)
            new_height = int(height * scale)
            return image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        return image
    
    def render_box(self):
        """渲染3D盒子"""
        if self.current_image is None:
            messagebox.showwarning("警告", "请先加载图片")
            return
        
        try:
            # 解析JSON数据
            json_str = self.json_text.get(1.0, tk.END).strip()
            if not json_str:
                messagebox.showwarning("警告", "请输入JSON数据")
                return
            
            box_data = json.loads(json_str)
            
            # 验证JSON格式 - 支持两种格式
            if 'bbox_3d' not in box_data:
                messagebox.showerror("错误", "JSON数据中缺少'bbox_3d'字段")
                return
            
            if isinstance(box_data['bbox_3d'], list):
                # 新格式：数组格式 [x, y, z, width, height, depth, roll, pitch, yaw]
                if len(box_data['bbox_3d']) < 9:
                    messagebox.showerror("错误", "bbox_3d数组必须包含9个元素: [x, y, z, width, height, depth, roll, pitch, yaw]")
                    return
            elif isinstance(box_data['bbox_3d'], dict):
                # 旧格式：对象格式
                required_fields = ['x', 'y', 'z', 'width', 'height', 'depth', 'roll', 'pitch', 'yaw']
                bbox_3d = box_data['bbox_3d']
                
                for field in required_fields:
                    if field not in bbox_3d:
                        messagebox.showerror("错误", f"bbox_3d中缺少必需字段: {field}")
                        return
            else:
                messagebox.showerror("错误", "bbox_3d必须是数组或对象格式")
                return
            
            # 先试用官方实现
            if isinstance(box_data['bbox_3d'], list) and len(box_data['bbox_3d']) == 9:
                # 生成相机参数
                cam_params = self.generate_camera_params(self.current_image)
                
                # 调试信息：显示相机参数状态
                if self.current_image_path:
                    # 如果有真实图片路径，提示使用伪参数
                    debug_info = f"使用伪相机参数进行渲染\n" \
                               f"图片尺寸: {self.current_image.size}\n" \
                               f"相机参数: fx={cam_params['fx']}, fy={cam_params['fy']}, cx={cam_params['cx']}, cy={cam_params['cy']}"
                    messagebox.showinfo("调试信息", debug_info)
                else:
                    # 演示图片
                    debug_info = f"演示模式 - 使用伪相机参数\n" \
                               f"图片尺寸: {self.current_image.size}\n" \
                               f"相机参数: fx={cam_params['fx']}, fy={cam_params['fy']}, cx={cam_params['cx']}, cy={cam_params['cy']}"
                    messagebox.showinfo("调试信息", debug_info)
                
                # 转换为PIL图像为numpy数组
                image_array = np.array(self.current_image)
                if len(image_array.shape) == 3:
                    # RGB转换为BGR用于OpenCV
                    import cv2
                    image_array = cv2.cvtColor(image_array, cv2.COLOR_RGB2BGR)
                
                # 使用官方实现进行渲染
                result_array = render_3d_box_official(image_array, box_data, cam_params)
                
                # 转换回 RGB 并转为PIL图像
                if len(result_array.shape) == 3:
                    result_array = cv2.cvtColor(result_array, cv2.COLOR_BGR2RGB)
                result_image = Image.fromarray(result_array)
                
                # 显示结果
                self.current_rendered_image = result_image
                self.display_image(result_image)
                
                messagebox.showinfo("成功", "3D盒子渲染完成！（使用官方实现 - 绿色边框）")
            else:
                # 回退到原有实现
                result_image = self.renderer.render_box_on_image(
                    self.current_image,
                    box_data,
                    show_axes=self.show_axes_var.get(),
                    show_info=self.show_info_var.get()
                )
                
                # 显示结果
                self.current_rendered_image = result_image
                self.display_image(result_image)
                
                messagebox.showinfo("成功", "3D盒子渲染完成！")
            
        except json.JSONDecodeError as e:
            messagebox.showerror("错误", f"JSON格式错误: {str(e)}")
        except Exception as e:
            messagebox.showerror("错误", f"渲染失败: {str(e)}")
    
    def save_result(self):
        """保存渲染结果"""
        if not hasattr(self, 'current_rendered_image'):
            messagebox.showwarning("警告", "请先渲染3D盒子")
            return
        
        file_path = filedialog.asksaveasfilename(
            title="保存渲染结果",
            defaultextension=".png",
            filetypes=[
                ("PNG文件", "*.png"),
                ("JPEG文件", "*.jpg"),
                ("所有文件", "*.*")
            ]
        )
        
        if file_path:
            try:
                self.current_rendered_image.save(file_path)
                messagebox.showinfo("成功", f"图片已保存到: {file_path}")
            except Exception as e:
                messagebox.showerror("错误", f"保存失败: {str(e)}")


def main():
    """主函数"""
    root = tk.Tk()
    app = Box3DRenderApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()