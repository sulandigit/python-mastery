"""
示例 1: 异步编程基础
演示同步 vs 异步的性能差异
"""

import asyncio
import time


# 同步版本
def download_file_sync(name):
    print(f"开始下载 {name}")
    time.sleep(2)  # 模拟耗时操作
    print(f"完成下载 {name}")
    return f"{name}_data"


def sync_example():
    print("=== 同步执行示例 ===")
    start = time.time()
    download_file_sync("文件1")
    download_file_sync("文件2")
    download_file_sync("文件3")
    print(f"总耗时: {time.time() - start:.2f}秒\n")


# 异步版本
async def download_file_async(name):
    print(f"开始下载 {name}")
    await asyncio.sleep(2)  # 异步等待
    print(f"完成下载 {name}")
    return f"{name}_data"


async def async_example():
    print("=== 异步执行示例 ===")
    start = time.time()
    await asyncio.gather(
        download_file_async("文件1"),
        download_file_async("文件2"),
        download_file_async("文件3")
    )
    print(f"总耗时: {time.time() - start:.2f}秒\n")


if __name__ == "__main__":
    # 运行同步版本 - 需要 6 秒
    sync_example()
    
    # 运行异步版本 - 只需要 2 秒
    asyncio.run(async_example())
