"""
练习答案: 泡茶示例
演示基本协程和并发执行
"""

import asyncio
import time


async def boil_water():
    """烧水需要 3 秒"""
    print("开始烧水...")
    await asyncio.sleep(3)
    print("水烧开了!")
    return "开水"


async def wash_teapot():
    """洗茶壶需要 1 秒"""
    print("开始洗茶壶...")
    await asyncio.sleep(1)
    print("茶壶洗好了!")
    return "干净的茶壶"


async def make_tea():
    """泡茶流程"""
    start = time.time()
    
    # 并发执行烧水和洗茶壶
    water, teapot = await asyncio.gather(
        boil_water(),
        wash_teapot()
    )
    
    print(f"有了 {water} 和 {teapot}")
    print("开始泡茶...")
    await asyncio.sleep(0.5)
    print("茶泡好了!")
    
    print(f"总耗时: {time.time() - start:.2f}秒")


if __name__ == "__main__":
    asyncio.run(make_tea())
