"""
分析不同的坐标解读方式
"""
import json
from PIL import Image, ImageDraw

def analyze_coordinate_interpretations():
    """分析不同的坐标解读方式"""
    print("=" * 60)
    print("坐标格式分析")
    print("=" * 60)
    
    # 你的数据
    bbox_array = [0.04, 0.02, 0.26, 0.08, 0.1, 0.09, 0.45, 0.35, 0.45]
    
    print("原始数据:", bbox_array)
    print()
    
    # 根据图像观察，水杯应该在右侧中间位置
    # 预期位置：x ≈ 0.7-0.8, y ≈ 0.6-0.7
    
    print("可能的坐标解读方式：")
    print()
    
    # 方式1：标准格式 [x, y, z, w, h, d, r, p, y]
    print("1. 标准格式 [x_center, y_center, z_center, width, height, depth, roll, pitch, yaw]:")
    print(f"   中心点: ({bbox_array[0]}, {bbox_array[1]}) = (4%, 2%) ← 左上角 ❌")
    print()
    
    # 方式2：不同的排列 [w, h, d, x, y, z, r, p, y]
    print("2. 可能格式 [width, height, depth, x_center, y_center, z_center, roll, pitch, yaw]:")
    print(f"   中心点: ({bbox_array[3]}, {bbox_array[4]}) = (8%, 10%) ← 左上角 ❌")
    print()
    
    # 方式3：[x, y, w, h, ...]
    print("3. 可能格式 [x1, y1, x2, y2, ...] (角点坐标):")
    print(f"   角点1: ({bbox_array[0]}, {bbox_array[1]}) = (4%, 2%)")
    print(f"   角点2: ({bbox_array[2]}, {bbox_array[3]}) = (26%, 8%)")
    print()
    
    # 方式4：查找较大的值
    print("4. 分析数值分布:")
    for i, val in enumerate(bbox_array):
        print(f"   索引{i}: {val:.3f} ({val*100:.1f}%)")
    print()
    
    # 寻找可能的x, y坐标
    large_values = [(i, val) for i, val in enumerate(bbox_array) if val > 0.3]
    print("5. 较大的值（可能是中心坐标）:")
    for i, val in large_values:
        print(f"   索引{i}: {val:.3f} ({val*100:.1f}%) ← 可能的坐标")
    print()
    
    # 方式5：尝试不同组合
    possible_centers = [
        (bbox_array[6], bbox_array[7]),  # (0.45, 0.35) = (45%, 35%)
        (bbox_array[7], bbox_array[8]),  # (0.35, 0.45) = (35%, 45%)
        (bbox_array[2], bbox_array[6]),  # (0.26, 0.45) = (26%, 45%)
    ]
    
    print("6. 可能的中心点组合:")
    for i, (x, y) in enumerate(possible_centers):
        print(f"   组合{i+1}: ({x:.2f}, {y:.2f}) = ({x*100:.0f}%, {y*100:.0f}%)")
        if 0.3 <= x <= 0.8 and 0.3 <= y <= 0.8:
            print(f"            ← 这个位置看起来合理！ ✓")
        else:
            print(f"            ← 位置不太对")
    
    return possible_centers

def create_test_images_with_different_interpretations():
    """创建不同解读方式的测试图像"""
    print("\n" + "=" * 60)
    print("创建测试图像对比")
    print("=" * 60)
    
    # 创建测试图像
    width, height = 800, 600
    bbox_array = [0.04, 0.02, 0.26, 0.08, 0.1, 0.09, 0.45, 0.35, 0.45]
    
    # 不同的解读方式
    interpretations = [
        {
            "name": "标准格式",
            "center": (bbox_array[0], bbox_array[1]),
            "size": (bbox_array[3], bbox_array[4]),
            "color": (255, 0, 0)  # 红色
        },
        {
            "name": "组合1 (0.45, 0.35)",
            "center": (bbox_array[6], bbox_array[7]),
            "size": (bbox_array[3], bbox_array[4]),
            "color": (0, 255, 0)  # 绿色
        },
        {
            "name": "组合2 (0.35, 0.45)",
            "center": (bbox_array[7], bbox_array[8]),
            "size": (bbox_array[3], bbox_array[4]),
            "color": (0, 0, 255)  # 蓝色
        }
    ]
    
    # 创建对比图像
    image = Image.new('RGB', (width, height), color=(240, 240, 240))
    draw = ImageDraw.Draw(image)
    
    # 绘制网格
    grid_size = 50
    for x in range(0, width, grid_size):
        draw.line([(x, 0), (x, height)], fill=(200, 200, 200), width=1)
    for y in range(0, height, grid_size):
        draw.line([(0, y), (width, y)], fill=(200, 200, 200), width=1)
    
    # 绘制不同解读方式的边界框
    for interp in interpretations:
        x_norm, y_norm = interp["center"]
        w_norm, h_norm = interp["size"]
        color = interp["color"]
        
        center_x = x_norm * width
        center_y = y_norm * height
        box_width = w_norm * width
        box_height = h_norm * height
        
        left = center_x - box_width / 2
        right = center_x + box_width / 2
        top = center_y - box_height / 2
        bottom = center_y + box_height / 2
        
        # 绘制边界框
        draw.rectangle([left, top, right, bottom], outline=color, width=3)
        # 绘制中心点
        draw.ellipse([center_x-5, center_y-5, center_x+5, center_y+5], fill=color)
        # 添加标签
        draw.text((left, top-20), interp["name"], fill=color)
    
    image.save("coordinate_interpretations_comparison.png")
    print("✓ 坐标解读对比图已保存为 coordinate_interpretations_comparison.png")
    
    # 创建单独的图像
    for i, interp in enumerate(interpretations):
        img = Image.new('RGB', (width, height), color=(240, 240, 240))
        d = ImageDraw.Draw(img)
        
        # 绘制网格
        for x in range(0, width, grid_size):
            d.line([(x, 0), (x, height)], fill=(200, 200, 200), width=1)
        for y in range(0, height, grid_size):
            d.line([(0, y), (width, y)], fill=(200, 200, 200), width=1)
        
        x_norm, y_norm = interp["center"]
        w_norm, h_norm = interp["size"]
        color = interp["color"]
        
        center_x = x_norm * width
        center_y = y_norm * height
        box_width = w_norm * width
        box_height = h_norm * height
        
        left = center_x - box_width / 2
        right = center_x + box_width / 2
        top = center_y - box_height / 2
        bottom = center_y + box_height / 2
        
        d.rectangle([left, top, right, bottom], outline=color, width=3)
        d.ellipse([center_x-5, center_y-5, center_x+5, center_y+5], fill=color)
        d.text((10, 10), f"{interp['name']}: 中心({x_norm:.2f}, {y_norm:.2f})", fill=color)
        
        img.save(f"test_interpretation_{i+1}.png")
    
    print("✓ 单独测试图像已保存")

if __name__ == "__main__":
    possible_centers = analyze_coordinate_interpretations()
    create_test_images_with_different_interpretations()
    
    print("\n" + "=" * 60)
    print("建议：")
    print("1. 查看生成的对比图像")
    print("2. 根据实际水杯位置选择正确的坐标解读方式")
    print("3. 更新渲染器代码使用正确的坐标映射")
    print("=" * 60)