# Python 异步编程教程

## 目录
1. [什么是异步编程](#什么是异步编程)
2. [协程基础概念](#协程基础概念)
3. [async/await 语法](#asyncawait-语法)
4. [创建和运行协程](#创建和运行协程)
5. [并发执行多个任务](#并发执行多个任务)
6. [异步上下文管理器](#异步上下文管理器)
7. [异步迭代器](#异步迭代器)
8. [实践练习](#实践练习)
9. [常见陷阱和最佳实践](#常见陷阱和最佳实践)

---

## 什么是异步编程

### 同步 vs 异步

**同步编程**：代码按顺序执行，每个操作必须等待前一个操作完成。

```python
import time

def download_file(name):
    print(f"开始下载 {name}")
    time.sleep(2)  # 模拟耗时操作
    print(f"完成下载 {name}")
    return f"{name}_data"

# 同步执行 - 总共需要 6 秒
start = time.time()
download_file("文件1")
download_file("文件2")
download_file("文件3")
print(f"总耗时: {time.time() - start:.2f}秒")
```

**异步编程**：在等待某个操作完成时，程序可以继续执行其他任务。

```python
import asyncio

async def download_file_async(name):
    print(f"开始下载 {name}")
    await asyncio.sleep(2)  # 异步等待
    print(f"完成下载 {name}")
    return f"{name}_data"

# 异步执行 - 总共只需要 2 秒
async def main():
    start = time.time()
    await asyncio.gather(
        download_file_async("文件1"),
        download_file_async("文件2"),
        download_file_async("文件3")
    )
    print(f"总耗时: {time.time() - start:.2f}秒")

# 运行异步代码
asyncio.run(main())
```

### 何时使用异步编程

异步编程特别适合 **I/O 密集型** 任务：
- 网络请求 (HTTP API 调用)
- 文件读写操作
- 数据库查询
- 等待用户输入

**不适合**：CPU 密集型任务（如复杂计算），这种情况应使用多进程。

---

## 协程基础概念

### 什么是协程 (Coroutine)

协程是一种可以暂停和恢复执行的函数。它是 Python 异步编程的核心。

### 协程的历史演进

Python 的异步编程经历了几个阶段的发展：

1. **生成器 (Generator)** - Python 2.5+
```python
def countdown(n):
    while n > 0:
        yield n
        n -= 1

# 使用生成器
for i in countdown(5):
    print(i)
```

2. **基于生成器的协程** - Python 3.4
```python
@asyncio.coroutine
def old_style_coroutine():
    yield from asyncio.sleep(1)
    return "完成"
```

3. **原生协程 (Native Coroutine)** - Python 3.5+ (推荐使用)
```python
async def modern_coroutine():
    await asyncio.sleep(1)
    return "完成"
```

---

## async/await 语法

### async 关键字

`async def` 定义一个协程函数。调用协程函数会返回一个协程对象，而不是直接执行函数体。

```python
async def greet(name):
    return f"你好, {name}!"

# 调用协程函数只会返回一个协程对象
coro = greet("小明")
print(coro)  # <coroutine object greet at 0x...>
print(type(coro))  # <class 'coroutine'>
```

### await 关键字

`await` 用于等待一个协程完成，并获取其结果。`await` 只能在 `async def` 函数内部使用。

```python
async def fetch_data():
    await asyncio.sleep(1)  # 等待 1 秒
    return {"user": "小明", "age": 25}

async def process_data():
    print("开始获取数据...")
    data = await fetch_data()  # 等待 fetch_data 完成
    print(f"获取到数据: {data}")
    return data

# 运行协程
asyncio.run(process_data())
```

### 语法规则

```python
# ✓ 正确：在 async 函数中使用 await
async def correct():
    result = await some_coroutine()
    return result

# ✗ 错误：在普通函数中使用 await
def wrong():
    result = await some_coroutine()  # SyntaxError!
    return result

# ✗ 错误：忘记使用 await
async def forgot_await():
    result = some_coroutine()  # 这只会返回协程对象，不会执行
    return result

# ✓ 正确：可以在 async 函数中调用普通函数
async def mixed():
    normal_result = normal_function()  # OK
    async_result = await async_function()  # OK
    return normal_result, async_result
```

---

## 创建和运行协程

### 方法 1: asyncio.run() (推荐)

这是运行异步代码最简单的方式（Python 3.7+）：

```python
import asyncio

async def main():
    print("Hello")
    await asyncio.sleep(1)
    print("World")

# 直接运行顶层协程
asyncio.run(main())
```

**注意**：`asyncio.run()` 会创建新的事件循环，因此不能在已运行的事件循环中调用。

### 方法 2: 手动管理事件循环

```python
import asyncio

async def main():
    await asyncio.sleep(1)
    return "完成"

# 获取事件循环
loop = asyncio.get_event_loop()

# 运行直到协程完成
result = loop.run_until_complete(main())
print(result)

# 关闭循环
loop.close()
```

### 方法 3: 在 Jupyter Notebook 中

Jupyter Notebook 已经运行了事件循环，可以直接使用 `await`：

```python
# 在 Jupyter 中可以直接这样写
await asyncio.sleep(1)
print("完成")
```

---

## 并发执行多个任务

### asyncio.gather() - 并发运行多个协程

```python
import asyncio
import time

async def task(name, delay):
    print(f"任务 {name} 开始")
    await asyncio.sleep(delay)
    print(f"任务 {name} 完成 (耗时 {delay}秒)")
    return f"结果_{name}"

async def main():
    start = time.time()
    
    # 并发执行三个任务
    results = await asyncio.gather(
        task("A", 2),
        task("B", 1),
        task("C", 3)
    )
    
    print(f"所有结果: {results}")
    print(f"总耗时: {time.time() - start:.2f}秒")

asyncio.run(main())
```

输出：
```
任务 A 开始
任务 B 开始
任务 C 开始
任务 B 完成 (耗时 1秒)
任务 A 完成 (耗时 2秒)
任务 C 完成 (耗时 3秒)
所有结果: ['结果_A', '结果_B', '结果_C']
总耗时: 3.00秒
```

### asyncio.create_task() - 创建任务对象

```python
async def fetch_user(user_id):
    await asyncio.sleep(1)
    return {"id": user_id, "name": f"用户{user_id}"}

async def main():
    # 创建任务（立即开始执行）
    task1 = asyncio.create_task(fetch_user(1))
    task2 = asyncio.create_task(fetch_user(2))
    task3 = asyncio.create_task(fetch_user(3))
    
    # 可以先做其他事情
    print("任务已创建，正在执行...")
    
    # 等待所有任务完成
    user1 = await task1
    user2 = await task2
    user3 = await task3
    
    print(f"获取到用户: {user1}, {user2}, {user3}")

asyncio.run(main())
```

### asyncio.wait() - 更灵活的任务控制

```python
async def task_with_timeout(name, delay):
    try:
        await asyncio.sleep(delay)
        return f"{name} 成功"
    except asyncio.CancelledError:
        return f"{name} 被取消"

async def main():
    tasks = [
        asyncio.create_task(task_with_timeout("任务1", 1)),
        asyncio.create_task(task_with_timeout("任务2", 3)),
        asyncio.create_task(task_with_timeout("任务3", 2))
    ]
    
    # 等待第一个任务完成
    done, pending = await asyncio.wait(
        tasks, 
        return_when=asyncio.FIRST_COMPLETED
    )
    
    print(f"第一个完成的任务: {done}")
    
    # 取消剩余任务
    for task in pending:
        task.cancel()

asyncio.run(main())
```

### 对比：gather vs create_task vs wait

| 方法 | 使用场景 | 特点 |
|------|----------|------|
| `asyncio.gather()` | 需要所有结果 | 简单易用，返回结果列表 |
| `asyncio.create_task()` | 需要单独控制任务 | 灵活，可以单独 await |
| `asyncio.wait()` | 需要高级控制 | 可以设置超时、取消等 |

---

## 异步上下文管理器

异步上下文管理器使用 `async with` 语法，适用于需要异步初始化和清理的资源。

### 定义异步上下文管理器

```python
import asyncio

class AsyncDatabase:
    async def __aenter__(self):
        print("连接数据库...")
        await asyncio.sleep(1)  # 模拟连接延迟
        print("数据库已连接")
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        print("关闭数据库连接...")
        await asyncio.sleep(0.5)  # 模拟关闭延迟
        print("数据库连接已关闭")
    
    async def query(self, sql):
        print(f"执行查询: {sql}")
        await asyncio.sleep(0.5)
        return [{"id": 1, "name": "数据"}]

async def main():
    async with AsyncDatabase() as db:
        results = await db.query("SELECT * FROM users")
        print(f"查询结果: {results}")

asyncio.run(main())
```

### 使用 contextlib.asynccontextmanager

```python
from contextlib import asynccontextmanager
import asyncio

@asynccontextmanager
async def async_file(filename):
    print(f"打开文件: {filename}")
    await asyncio.sleep(0.1)
    
    file_obj = {"name": filename, "content": "文件内容"}
    
    try:
        yield file_obj
    finally:
        print(f"关闭文件: {filename}")
        await asyncio.sleep(0.1)

async def main():
    async with async_file("data.txt") as f:
        print(f"读取文件: {f}")

asyncio.run(main())
```

---

## 异步迭代器

异步迭代器允许在迭代过程中执行异步操作。

### 定义异步迭代器

```python
import asyncio

class AsyncCounter:
    def __init__(self, start, end):
        self.current = start
        self.end = end
    
    def __aiter__(self):
        return self
    
    async def __anext__(self):
        if self.current >= self.end:
            raise StopAsyncIteration
        
        await asyncio.sleep(0.5)  # 模拟异步操作
        self.current += 1
        return self.current - 1

async def main():
    async for num in AsyncCounter(1, 6):
        print(f"当前数字: {num}")

asyncio.run(main())
```

### 异步生成器

```python
import asyncio

async def async_range(start, end):
    """异步生成器"""
    for i in range(start, end):
        await asyncio.sleep(0.5)
        yield i

async def main():
    print("使用异步生成器:")
    async for num in async_range(1, 6):
        print(f"数字: {num}")

asyncio.run(main())
```

### 实际应用：分页 API 调用

```python
import asyncio

class AsyncPaginator:
    def __init__(self, total_pages):
        self.total_pages = total_pages
        self.current_page = 0
    
    def __aiter__(self):
        return self
    
    async def __anext__(self):
        if self.current_page >= self.total_pages:
            raise StopAsyncIteration
        
        # 模拟 API 调用
        await asyncio.sleep(0.5)
        self.current_page += 1
        return {
            "page": self.current_page,
            "data": [f"项目{i}" for i in range(10)]
        }

async def fetch_all_data():
    all_items = []
    async for page in AsyncPaginator(total_pages=3):
        print(f"获取第 {page['page']} 页")
        all_items.extend(page['data'])
    return all_items

async def main():
    items = await fetch_all_data()
    print(f"共获取 {len(items)} 个项目")

asyncio.run(main())
```

---

## 实践练习

### 练习 1: 基础协程

创建一个异步函数，模拟泡茶的过程：

```python
import asyncio

async def boil_water():
    """烧水需要 3 秒"""
    print("开始烧水...")
    # TODO: 等待 3 秒
    print("水烧开了!")
    return "开水"

async def wash_teapot():
    """洗茶壶需要 1 秒"""
    print("开始洗茶壶...")
    # TODO: 等待 1 秒
    print("茶壶洗好了!")
    return "干净的茶壶"

async def make_tea():
    """泡茶流程"""
    # TODO: 并发执行烧水和洗茶壶
    # TODO: 等待两个任务都完成
    print("开始泡茶...")
    await asyncio.sleep(0.5)
    print("茶泡好了!")

# TODO: 运行 make_tea()
```

<details>
<summary>查看答案</summary>

```python
import asyncio
import time

async def boil_water():
    print("开始烧水...")
    await asyncio.sleep(3)
    print("水烧开了!")
    return "开水"

async def wash_teapot():
    print("开始洗茶壶...")
    await asyncio.sleep(1)
    print("茶壶洗好了!")
    return "干净的茶壶"

async def make_tea():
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

asyncio.run(make_tea())
```
</details>

### 练习 2: 异步下载器

创建一个异步下载器，模拟下载多个文件：

```python
import asyncio
import random

async def download_file(url, file_id):
    """
    模拟下载文件
    - url: 文件地址
    - file_id: 文件编号
    """
    print(f"[文件{file_id}] 开始下载: {url}")
    
    # 随机下载时间 (1-3秒)
    download_time = random.uniform(1, 3)
    # TODO: 等待下载完成
    
    print(f"[文件{file_id}] 下载完成: {url}")
    return f"file_{file_id}.dat"

async def download_multiple_files(urls):
    """下载多个文件"""
    # TODO: 并发下载所有文件
    # TODO: 返回所有文件名
    pass

async def main():
    urls = [
        "https://example.com/file1.zip",
        "https://example.com/file2.zip",
        "https://example.com/file3.zip",
        "https://example.com/file4.zip",
        "https://example.com/file5.zip"
    ]
    
    # TODO: 调用 download_multiple_files
    # TODO: 打印结果

# TODO: 运行 main()
```

<details>
<summary>查看答案</summary>

```python
import asyncio
import random
import time

async def download_file(url, file_id):
    print(f"[文件{file_id}] 开始下载: {url}")
    
    download_time = random.uniform(1, 3)
    await asyncio.sleep(download_time)
    
    print(f"[文件{file_id}] 下载完成: {url} (耗时 {download_time:.2f}秒)")
    return f"file_{file_id}.dat"

async def download_multiple_files(urls):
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

asyncio.run(main())
```
</details>

### 练习 3: 异步生产者-消费者

实现一个异步的生产者-消费者模式：

```python
import asyncio

async def producer(queue, n):
    """
    生产者：生产 n 个项目放入队列
    """
    for i in range(n):
        item = f"项目{i+1}"
        # TODO: 将 item 放入队列
        print(f"生产: {item}")
        await asyncio.sleep(0.5)
    
    # 生产完成，放入结束标记
    # TODO: 放入 None 作为结束标记

async def consumer(queue, consumer_id):
    """
    消费者：从队列中取出项目并处理
    """
    while True:
        # TODO: 从队列中获取项目
        item = None
        
        if item is None:
            # 收到结束标记
            break
        
        print(f"[消费者{consumer_id}] 处理: {item}")
        # TODO: 模拟处理时间 (1秒)

async def main():
    # 创建队列
    queue = asyncio.Queue()
    
    # TODO: 启动 1 个生产者（生产 10 个项目）
    # TODO: 启动 3 个消费者
    # TODO: 等待所有任务完成

# TODO: 运行 main()
```

<details>
<summary>查看答案</summary>

```python
import asyncio

async def producer(queue, n):
    for i in range(n):
        item = f"项目{i+1}"
        await queue.put(item)
        print(f"生产: {item}")
        await asyncio.sleep(0.5)
    
    # 为每个消费者放入一个结束标记
    # 这里简化处理，假设消费者数量已知
    print("生产完成")

async def consumer(queue, consumer_id):
    while True:
        item = await queue.get()
        
        if item is None:
            break
        
        print(f"[消费者{consumer_id}] 处理: {item}")
        await asyncio.sleep(1)
        queue.task_done()

async def main():
    queue = asyncio.Queue()
    
    # 启动生产者和消费者
    producer_task = asyncio.create_task(producer(queue, 10))
    
    # 创建 3 个消费者
    consumer_tasks = [
        asyncio.create_task(consumer(queue, i+1))
        for i in range(3)
    ]
    
    # 等待生产者完成
    await producer_task
    
    # 等待队列清空
    await queue.join()
    
    # 发送结束信号给消费者
    for _ in consumer_tasks:
        await queue.put(None)
    
    # 等待所有消费者完成
    await asyncio.gather(*consumer_tasks)
    print("所有任务完成!")

asyncio.run(main())
```
</details>

---

## 常见陷阱和最佳实践

### 陷阱 1: 忘记使用 await

```python
# ✗ 错误
async def bad_example():
    # 这只会返回协程对象，不会执行
    result = fetch_data()
    return result

# ✓ 正确
async def good_example():
    result = await fetch_data()
    return result
```

### 陷阱 2: 在同步代码中调用异步函数

```python
# ✗ 错误：不能在普通函数中 await
def sync_function():
    data = await async_function()  # SyntaxError!
    return data

# ✓ 正确：使用 asyncio.run()
def sync_function():
    data = asyncio.run(async_function())
    return data
```

### 陷阱 3: 阻塞事件循环

```python
import time
import asyncio

# ✗ 错误：使用阻塞的 sleep
async def bad_sleep():
    time.sleep(1)  # 这会阻塞整个事件循环!
    return "完成"

# ✓ 正确：使用异步 sleep
async def good_sleep():
    await asyncio.sleep(1)  # 不会阻塞事件循环
    return "完成"
```

### 陷阱 4: 忘记并发执行

```python
# ✗ 低效：顺序执行
async def sequential():
    result1 = await task1()  # 等待 task1
    result2 = await task2()  # 然后等待 task2
    result3 = await task3()  # 然后等待 task3
    return [result1, result2, result3]

# ✓ 高效：并发执行
async def concurrent():
    results = await asyncio.gather(
        task1(),
        task2(),
        task3()
    )
    return results
```

### 陷阱 5: 未处理异常

```python
async def risky_task():
    await asyncio.sleep(1)
    raise ValueError("出错了!")

# ✗ 错误：异常会被忽略
async def bad_error_handling():
    task = asyncio.create_task(risky_task())
    # 任务失败了，但没有人知道
    await asyncio.sleep(2)

# ✓ 正确：捕获异常
async def good_error_handling():
    task = asyncio.create_task(risky_task())
    try:
        await task
    except ValueError as e:
        print(f"捕获到错误: {e}")
```

### 最佳实践 1: 使用 asyncio.run() 作为入口点

```python
async def main():
    # 你的异步代码
    pass

if __name__ == "__main__":
    asyncio.run(main())
```

### 最佳实践 2: 为长时间运行的任务设置超时

```python
async def fetch_with_timeout(url):
    try:
        async with asyncio.timeout(5):  # Python 3.11+
            return await fetch_data(url)
    except asyncio.TimeoutError:
        print("请求超时")
        return None

# Python 3.10 及更早版本
async def fetch_with_timeout_old(url):
    try:
        return await asyncio.wait_for(fetch_data(url), timeout=5)
    except asyncio.TimeoutError:
        print("请求超时")
        return None
```

### 最佳实践 3: 正确清理资源

```python
async def proper_cleanup():
    tasks = []
    try:
        # 创建任务
        for i in range(10):
            task = asyncio.create_task(some_operation(i))
            tasks.append(task)
        
        # 等待所有任务
        results = await asyncio.gather(*tasks)
        return results
    
    except Exception as e:
        # 出错时取消所有任务
        for task in tasks:
            task.cancel()
        
        # 等待任务真正取消
        await asyncio.gather(*tasks, return_exceptions=True)
        raise
```

### 最佳实践 4: 使用异步库

当需要执行 I/O 操作时，使用异步版本的库：

```python
# ✗ 不推荐：使用同步库
import requests
async def bad_http_request():
    response = requests.get("https://api.example.com")  # 阻塞!
    return response.json()

# ✓ 推荐：使用异步库
import aiohttp
async def good_http_request():
    async with aiohttp.ClientSession() as session:
        async with session.get("https://api.example.com") as response:
            return await response.json()
```

常用的异步库：
- `aiohttp` - HTTP 客户端/服务器
- `aiofiles` - 异步文件操作
- `asyncpg` - PostgreSQL 数据库
- `motor` - MongoDB 数据库

---

## 总结

1. **异步编程核心**：使用 `async def` 定义协程，用 `await` 等待异步操作
2. **运行协程**：使用 `asyncio.run()` 作为程序入口
3. **并发执行**：使用 `asyncio.gather()` 或 `asyncio.create_task()` 并发运行多个任务
4. **避免阻塞**：永远不要在异步函数中使用阻塞操作（如 `time.sleep()`、同步 I/O）
5. **异常处理**：始终处理异步任务中的异常
6. **使用异步库**：对于 I/O 操作，使用专门的异步库

## 参考资源

- [Python 官方文档 - asyncio](https://docs.python.org/zh-cn/3/library/asyncio.html)
- [Real Python - Async IO in Python](https://realpython.com/async-io-python/)
- [PEP 492 - Coroutines with async and await syntax](https://www.python.org/dev/peps/pep-0492/)

---

**练习建议**：从简单的示例开始，逐步尝试更复杂的并发场景。最好的学习方式是实际编写和运行代码！
