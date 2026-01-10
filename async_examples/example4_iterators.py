"""
示例 4: 异步迭代器和生成器
演示 async for 的使用
"""

import asyncio


class AsyncCounter:
    """异步计数器"""
    
    def __init__(self, start, end, delay=0.5):
        self.current = start
        self.end = end
        self.delay = delay
    
    def __aiter__(self):
        return self
    
    async def __anext__(self):
        if self.current >= self.end:
            raise StopAsyncIteration
        
        await asyncio.sleep(self.delay)
        self.current += 1
        return self.current - 1


async def async_range(start, end, delay=0.3):
    """异步生成器"""
    for i in range(start, end):
        await asyncio.sleep(delay)
        yield i


class AsyncPaginator:
    """异步分页器 - 模拟分页 API 调用"""
    
    def __init__(self, total_items, page_size=10):
        self.total_items = total_items
        self.page_size = page_size
        self.current_page = 0
        self.total_pages = (total_items + page_size - 1) // page_size
    
    def __aiter__(self):
        return self
    
    async def __anext__(self):
        if self.current_page >= self.total_pages:
            raise StopAsyncIteration
        
        # 模拟 API 调用延迟
        await asyncio.sleep(0.5)
        
        start = self.current_page * self.page_size
        end = min(start + self.page_size, self.total_items)
        
        self.current_page += 1
        
        return {
            "page": self.current_page,
            "total_pages": self.total_pages,
            "items": [f"项目{i}" for i in range(start, end)]
        }


async def example1_basic_async_iteration():
    """示例 1: 基本异步迭代"""
    print("=== 示例 1: 异步计数器 ===")
    async for num in AsyncCounter(1, 6):
        print(f"计数: {num}")


async def example2_async_generator():
    """示例 2: 异步生成器"""
    print("\n=== 示例 2: 异步生成器 ===")
    async for num in async_range(10, 15):
        print(f"生成的数字: {num}")


async def example3_paginator():
    """示例 3: 异步分页器"""
    print("\n=== 示例 3: 异步分页 API 调用 ===")
    
    all_items = []
    async for page_data in AsyncPaginator(total_items=25, page_size=10):
        print(f"第 {page_data['page']}/{page_data['total_pages']} 页")
        print(f"  获取 {len(page_data['items'])} 个项目")
        all_items.extend(page_data['items'])
    
    print(f"\n总共获取 {len(all_items)} 个项目")


async def example4_async_comprehension():
    """示例 4: 异步推导式"""
    print("\n=== 示例 4: 异步推导式 ===")
    
    # 异步列表推导式
    print("使用异步列表推导式:")
    squares = [x ** 2 async for x in async_range(1, 6, delay=0.2)]
    print(f"平方数: {squares}")
    
    # 异步生成器表达式
    print("\n使用异步生成器表达式:")
    cubes_gen = (x ** 3 async for x in async_range(1, 6, delay=0.2))
    async for cube in cubes_gen:
        print(f"立方数: {cube}")


async def example5_concurrent_iteration():
    """示例 5: 并发处理异步迭代"""
    print("\n=== 示例 5: 并发处理多个异步迭代器 ===")
    
    async def process_counter(name, start, end):
        print(f"\n[{name}] 开始处理")
        async for num in AsyncCounter(start, end, delay=0.3):
            print(f"[{name}] {num}")
        print(f"[{name}] 完成")
    
    # 并发运行多个迭代器
    await asyncio.gather(
        process_counter("计数器A", 1, 5),
        process_counter("计数器B", 10, 14),
        process_counter("计数器C", 20, 23)
    )


async def main():
    import time
    start = time.time()
    
    await example1_basic_async_iteration()
    await example2_async_generator()
    await example3_paginator()
    await example4_async_comprehension()
    await example5_concurrent_iteration()
    
    print(f"\n总耗时: {time.time() - start:.2f}秒")


if __name__ == "__main__":
    asyncio.run(main())
