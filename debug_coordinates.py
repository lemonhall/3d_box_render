"""
调试坐标计算 - 验证3D盒子位置是否正确
"""
import json
from PIL import Image, ImageDraw
from renderer import Box3DRenderer


def debug_coordinates():
    """调试坐标计算"""
    print("=" * 60)
    print("坐标调试工具")
    print("=" * 60)
    
    # 你的数据
    data = {
        "bbox_3d": [0.04, 0.02, 0.26, 0.08, 0.1, 0.09, 0.45, 0.35, 0.45],
        "label": "粉色水杯"
    }
    
    # 假设图像尺寸（根据你提供的信息）
    image_width = 3024
    image_height = 4032
    
    bbox_array = data['bbox_3d']
    x_norm, y_norm = bbox_array[0], bbox_array[1]
    w_norm, h_norm = bbox_array[3], bbox_array[4]
    
    # 计算实际像素坐标
    center_x = x_norm * image_width
    center_y = y_norm * image_height
    box_width = w_norm * image_width
    box_height = h_norm * image_height
    
    # 计算边界框的角点
    left = center_x - box_width / 2
    right = center_x + box_width / 2
    top = center_y - box_height / 2
    bottom = center_y + box_height / 2
    
    print(f"图像尺寸: {image_width} × {image_height}")
    print()
    print("归一化坐标:")
    print(f"  中心点: ({x_norm:.3f}, {y_norm:.3f})")
    print(f"  尺寸: {w_norm:.3f} × {h_norm:.3f}")
    print()
    print("像素坐标:")
    print(f"  中心点: ({center_x:.1f}, {center_y:.1f})")
    print(f"  尺寸: {box_width:.1f} × {box_height:.1f}")
    print()
    print("边界框角点:")
    print(f"  左上角: ({left:.1f}, {top:.1f})")
    print(f"  右下角: ({right:.1f}, {bottom:.1f})")
    print()
    print("相对位置分析:")
    print(f"  X方向: {x_norm*100:.1f}% (0%=最左, 100%=最右)")
    print(f"  Y方向: {y_norm*100:.1f}% (0%=最上, 100%=最下)")
    print(f"  宽度占比: {w_norm*100:.1f}%")
    print(f"  高度占比: {h_norm*100:.1f}%")
    
    # 创建一个简化的可视化
    print()
    print("位置示意图 (相对于图像):")
    print("┌" + "─" * 50 + "┐")
    
    # 计算在示意图中的位置
    box_x_in_diagram = int(x_norm * 50)
    box_y_in_diagram = int(y_norm * 20)
    
    for y in range(20):
        line = "│"
        for x in range(50):
            if y == box_y_in_diagram and abs(x - box_x_in_diagram) <= 2:
                line += "█"  # 表示盒子
            elif y == box_y_in_diagram and x == box_x_in_diagram:
                line += "●"  # 表示中心点
            else:
                line += " "
        line += "│"
        print(line)
    
    print("└" + "─" * 50 + "┘")
    print("● = 盒子中心位置, █ = 盒子范围")
    
    return center_x, center_y, box_width, box_height


def create_test_image_with_box():
    """创建一个测试图像来验证坐标"""
    print("\n" + "=" * 60)
    print("创建测试图像验证")
    print("=" * 60)
    
    # 创建一个高分辨率的测试图像（模拟你的图像尺寸）
    test_width, test_height = 1200, 1600  # 缩放版本，保持比例
    image = Image.new('RGB', (test_width, test_height), color=(200, 200, 200))
    draw = ImageDraw.Draw(image)
    
    # 绘制网格
    grid_size = 100
    for x in range(0, test_width, grid_size):
        draw.line([(x, 0), (x, test_height)], fill=(150, 150, 150), width=1)
    for y in range(0, test_height, grid_size):
        draw.line([(0, y), (test_width, y)], fill=(150, 150, 150), width=1)
    
    # 数据
    data = {
        "bbox_3d": [0.04, 0.02, 0.26, 0.08, 0.1, 0.09, 0.45, 0.35, 0.45],
        "label": "粉色水杯"
    }
    
    # 渲染3D盒子
    renderer = Box3DRenderer()
    result_image = renderer.render_box_on_image(image, data)
    
    # 保存结果
    result_image.save("debug_coordinates_test.png")
    print("✓ 测试图像已保存为 debug_coordinates_test.png")
    print(f"✓ 图像尺寸: {test_width} × {test_height}")
    
    # 手动绘制2D边界框作为对比
    bbox_array = data['bbox_3d']
    x_norm, y_norm = bbox_array[0], bbox_array[1]
    w_norm, h_norm = bbox_array[3], bbox_array[4]
    
    center_x = x_norm * test_width
    center_y = y_norm * test_height
    box_width = w_norm * test_width
    box_height = h_norm * test_height
    
    left = center_x - box_width / 2
    right = center_x + box_width / 2
    top = center_y - box_height / 2
    bottom = center_y + box_height / 2
    
    # 创建2D对比图
    image_2d = image.copy()
    draw_2d = ImageDraw.Draw(image_2d)
    draw_2d.rectangle([left, top, right, bottom], outline=(255, 0, 0), width=3)
    draw_2d.ellipse([center_x-5, center_y-5, center_x+5, center_y+5], fill=(255, 0, 0))
    
    image_2d.save("debug_2d_box_comparison.png")
    print("✓ 2D对比图已保存为 debug_2d_box_comparison.png")


if __name__ == "__main__":
    # 运行调试
    debug_coordinates()
    create_test_image_with_box()
    
    print("\n" + "=" * 60)
    print("调试完成！请查看生成的图像文件来验证坐标是否正确。")
    print("=" * 60)