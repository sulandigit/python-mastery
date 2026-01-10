"""
练习答案: 异步下载器
演示并发下载多个文件
"""

import asyncio
import random
import time


async def download_file(url, file_id):
    """
    模拟下载文件
    - url: 文件地址
    - file_id: 文件编号
    """
    print(f"[文件{file_id}] 开始下载: {url}")
    
    # 随机下载时间 (1-3秒)
    download_time = random.uniform(1, 3)
    await asyncio.sleep(download_time)
    
    print(f"[文件{file_id}] 下载完成: {url} (耗时 {download_time:.2f}秒)")
    return f"file_{file_id}.dat"


async def download_multiple_files(urls):
    """下载多个文件"""
    tasks = [
        download_file(url, i+1) 
        for i, url in enumerate(urls)
    ]
    return await asyncio.gather(*tasks)


async def main():
    urls = [
        "https://example.com/file1.zip",
        "https://example.com/file2.zip",
        "https://example.com/file3.zip",
        "https://example.com/file4.zip",
        "https://example.com/file5.zip"
    ]
    
    start = time.time()
    files = await download_multiple_files(urls)
    elapsed = time.time() - start
    
    print(f"\n下载完成! 共 {len(files)} 个文件")
    print(f"总耗时: {elapsed:.2f}秒")
    print(f"文件列表: {files}")


if __name__ == "__main__":
    asyncio.run(main())
