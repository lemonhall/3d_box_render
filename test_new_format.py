"""
测试新JSON格式的3D盒子渲染
"""
import json
from PIL import Image
from renderer import Box3DRenderer


def test_new_format():
    """测试新的数组格式"""
    print("开始测试新的JSON格式...")
    
    # 创建渲染器
    renderer = Box3DRenderer()
    
    # 创建测试图像
    test_image = renderer.create_demo_image_with_box(800, 600)
    print("✓ 创建测试图像成功")
    
    # 你的新格式数据
    new_format_data = {
        "bbox_3d": [0.04, 0.02, 0.26, 0.08, 0.1, 0.09, 0.45, 0.35, 0.45], 
        "label": "粉色水杯"
    }
    
    print("测试数据:")
    print(json.dumps(new_format_data, indent=2, ensure_ascii=False))
    
    # 渲染3D盒子
    try:
        result_image = renderer.render_box_on_image(test_image, new_format_data)
        print("✓ 新格式3D盒子渲染成功")
        
        # 保存结果
        result_image.save("test_new_format_result.png")
        print("✓ 结果图像已保存为 test_new_format_result.png")
        
        print(f"✓ 图像尺寸: {result_image.size}")
        
        return True
        
    except Exception as e:
        print(f"✗ 渲染失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_old_format():
    """测试旧的对象格式"""
    print("\n开始测试旧的JSON格式...")
    
    # 创建渲染器
    renderer = Box3DRenderer()
    
    # 创建测试图像
    test_image = renderer.create_demo_image_with_box(800, 600)
    
    # 旧格式数据
    old_format_data = {
        "category": "药瓶",
        "bbox_3d": {
            "x": 0.02,
            "y": 0.08,
            "z": 0.36,
            "width": 0.07,
            "height": 0.12,
            "depth": 0.07,
            "roll": 0.5,
            "pitch": 0.2,
            "yaw": 0.5
        }
    }
    
    # 渲染3D盒子
    try:
        result_image = renderer.render_box_on_image(test_image, old_format_data)
        print("✓ 旧格式3D盒子渲染成功")
        
        # 保存结果
        result_image.save("test_old_format_result.png")
        print("✓ 结果图像已保存为 test_old_format_result.png")
        
        return True
        
    except Exception as e:
        print(f"✗ 渲染失败: {e}")
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("3D盒子渲染器 - 多格式测试")
    print("=" * 60)
    
    # 运行测试
    new_test = test_new_format()
    old_test = test_old_format()
    
    print("\n" + "=" * 60)
    print("测试结果:")
    print(f"新格式(数组): {'通过' if new_test else '失败'}")
    print(f"旧格式(对象): {'通过' if old_test else '失败'}")
    
    if new_test and old_test:
        print("✓ 所有格式测试通过！应用程序支持多种JSON格式。")
    else:
        print("✗ 部分测试失败，请检查错误信息。")
    print("=" * 60)