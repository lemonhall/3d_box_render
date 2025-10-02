"""
测试脚本 - 验证3D盒子渲染功能
"""
import json
from PIL import Image
from renderer import Box3DRenderer


def test_rendering():
    """测试渲染功能"""
    print("开始测试3D盒子渲染...")
    
    # 创建渲染器
    renderer = Box3DRenderer()
    
    # 创建演示图像
    demo_image = renderer.create_demo_image_with_box(800, 600)
    print("✓ 演示图像创建成功")
    
    # 测试数据
    test_data = {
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
        },
        "note": "数值为基于图像视觉的估算值，非精确测量。坐标系：X向右，Y向下，Z向前（从相机指向物体）。"
    }
    
    # 渲染3D盒子
    try:
        result_image = renderer.render_box_on_image(demo_image, test_data)
        print("✓ 3D盒子渲染成功")
        
        # 保存结果
        result_image.save("test_result.png")
        print("✓ 结果图像已保存为 test_result.png")
        
        print(f"✓ 图像尺寸: {result_image.size}")
        
        return True
        
    except Exception as e:
        print(f"✗ 渲染失败: {e}")
        return False


def test_json_parsing():
    """测试JSON解析功能"""
    print("\n开始测试JSON解析...")
    
    # 测试JSON字符串
    json_str = """{
    "category": "测试物体",
    "bbox_3d": {
        "x": 0.1,
        "y": 0.2,
        "z": 0.3,
        "width": 0.05,
        "height": 0.08,
        "depth": 0.04,
        "roll": 0.1,
        "pitch": 0.2,
        "yaw": 0.3
    }
}"""
    
    try:
        data = json.loads(json_str)
        print("✓ JSON解析成功")
        print(f"  类别: {data['category']}")
        print(f"  中心坐标: ({data['bbox_3d']['x']}, {data['bbox_3d']['y']}, {data['bbox_3d']['z']})")
        return True
        
    except Exception as e:
        print(f"✗ JSON解析失败: {e}")
        return False


if __name__ == "__main__":
    print("=" * 50)
    print("3D盒子渲染器测试")
    print("=" * 50)
    
    # 运行测试
    json_test = test_json_parsing()
    render_test = test_rendering()
    
    print("\n" + "=" * 50)
    print("测试结果:")
    print(f"JSON解析: {'通过' if json_test else '失败'}")
    print(f"渲染功能: {'通过' if render_test else '失败'}")
    
    if json_test and render_test:
        print("✓ 所有测试通过！应用程序可以正常使用。")
    else:
        print("✗ 部分测试失败，请检查错误信息。")
    print("=" * 50)