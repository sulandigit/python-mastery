"""
Python 协程(Coroutine)使用教程
================================

协程是一种轻量级的并发编程方式，适用于I/O密集型任务。
Python 3.5+ 引入了 async/await 语法来支持原生协程。
"""

import asyncio
import time


# ============================================
# 1. 基础协程定义与调用
# ============================================

async def hello_coroutine():
    """最简单的协程函数"""
    print("Hello, 协程!")
    return "协程执行完成"


async def demo_basic():
    """演示基础协程调用"""
    print("\n--- 基础协程演示 ---")
    result = await hello_coroutine()
    print(f"返回值: {result}")


# ============================================
# 2. await 关键字 - 等待异步操作
# ============================================

async def fetch_data(name: str, delay: float) -> str:
    """模拟异步获取数据"""
    print(f"开始获取 {name} 的数据...")
    await asyncio.sleep(delay)  # 模拟I/O操作
    print(f"{name} 的数据获取完成")
    return f"{name}_data"


async def demo_await():
    """演示 await 的使用"""
    print("\n--- await 关键字演示 ---")
    start = time.time()
    
    # 顺序执行 - 总耗时是各任务时间之和
    data1 = await fetch_data("任务A", 1)
    data2 = await fetch_data("任务B", 1)
    
    print(f"顺序执行耗时: {time.time() - start:.2f}秒")
    print(f"获取的数据: {data1}, {data2}")


# ============================================
# 3. asyncio.gather - 并发执行多个协程
# ============================================

async def demo_gather():
    """演示 gather 并发执行"""
    print("\n--- asyncio.gather 并发演示 ---")
    start = time.time()
    
    # 并发执行 - 总耗时约等于最长任务的时间
    results = await asyncio.gather(
        fetch_data("任务1", 1),
        fetch_data("任务2", 1.5),
        fetch_data("任务3", 0.5),
    )
    
    print(f"并发执行耗时: {time.time() - start:.2f}秒")
    print(f"所有结果: {results}")


# ============================================
# 4. asyncio.create_task - 创建任务
# ============================================

async def demo_create_task():
    """演示 create_task 创建并发任务"""
    print("\n--- asyncio.create_task 演示 ---")
    start = time.time()
    
    # 创建任务后立即开始执行
    task1 = asyncio.create_task(fetch_data("Task-A", 1))
    task2 = asyncio.create_task(fetch_data("Task-B", 1))
    
    print("任务已创建，等待完成...")
    
    # 等待任务完成
    result1 = await task1
    result2 = await task2
    
    print(f"耗时: {time.time() - start:.2f}秒")
    print(f"结果: {result1}, {result2}")


# ============================================
# 5. 异常处理
# ============================================

async def risky_operation(should_fail: bool):
    """可能失败的操作"""
    await asyncio.sleep(0.1)
    if should_fail:
        raise ValueError("操作失败!")
    return "操作成功"


async def demo_exception():
    """演示协程中的异常处理"""
    print("\n--- 异常处理演示 ---")
    
    # 方式1: try-except
    try:
        result = await risky_operation(True)
    except ValueError as e:
        print(f"捕获异常: {e}")
    
    # 方式2: gather with return_exceptions
    results = await asyncio.gather(
        risky_operation(False),
        risky_operation(True),
        return_exceptions=True  # 异常作为结果返回而不是抛出
    )
    print(f"gather结果(含异常): {results}")


# ============================================
# 6. asyncio.wait_for - 超时控制
# ============================================

async def slow_operation():
    """耗时操作"""
    await asyncio.sleep(5)
    return "完成"


async def demo_timeout():
    """演示超时控制"""
    print("\n--- 超时控制演示 ---")
    
    try:
        result = await asyncio.wait_for(slow_operation(), timeout=1.0)
        print(f"结果: {result}")
    except asyncio.TimeoutError:
        print("操作超时!")


# ============================================
# 7. 异步迭代器
# ============================================

class AsyncCounter:
    """异步迭代器示例"""
    
    def __init__(self, stop: int):
        self.current = 0
        self.stop = stop
    
    def __aiter__(self):
        return self
    
    async def __anext__(self):
        if self.current >= self.stop:
            raise StopAsyncIteration
        await asyncio.sleep(0.2)  # 模拟异步操作
        self.current += 1
        return self.current


async def demo_async_iterator():
    """演示异步迭代器"""
    print("\n--- 异步迭代器演示 ---")
    
    async for num in AsyncCounter(5):
        print(f"数字: {num}")


# ============================================
# 8. 异步上下文管理器
# ============================================

class AsyncResource:
    """异步上下文管理器示例"""
    
    def __init__(self, name: str):
        self.name = name
    
    async def __aenter__(self):
        print(f"异步获取资源: {self.name}")
        await asyncio.sleep(0.1)
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        print(f"异步释放资源: {self.name}")
        await asyncio.sleep(0.1)
        return False


async def demo_async_context():
    """演示异步上下文管理器"""
    print("\n--- 异步上下文管理器演示 ---")
    
    async with AsyncResource("数据库连接") as resource:
        print(f"正在使用资源: {resource.name}")


# ============================================
# 9. 信号量 - 控制并发数量
# ============================================

async def limited_task(sem: asyncio.Semaphore, task_id: int):
    """受信号量限制的任务"""
    async with sem:
        print(f"任务 {task_id} 开始执行")
        await asyncio.sleep(0.5)
        print(f"任务 {task_id} 执行完毕")


async def demo_semaphore():
    """演示信号量控制并发"""
    print("\n--- 信号量并发控制演示 ---")
    
    sem = asyncio.Semaphore(2)  # 最多同时执行2个任务
    
    tasks = [limited_task(sem, i) for i in range(5)]
    await asyncio.gather(*tasks)


# ============================================
# 主程序
# ============================================

async def main():
    """运行所有演示"""
    await demo_basic()
    await demo_await()
    await demo_gather()
    await demo_create_task()
    await demo_exception()
    await demo_timeout()
    await demo_async_iterator()
    await demo_async_context()
    await demo_semaphore()
    
    print("\n" + "=" * 50)
    print("协程教程演示完成!")
    print("=" * 50)


if __name__ == "__main__":
    # Python 3.7+ 推荐方式
    asyncio.run(main())
