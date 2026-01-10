# Python 异步编程示例代码

本目录包含与教程配套的可运行示例代码。

## 示例文件

### 基础示例
- `example1_basic.py` - 同步 vs 异步性能对比
- `example2_tasks.py` - 创建和管理异步任务
- `example3_context_manager.py` - 异步上下文管理器
- `example4_iterators.py` - 异步迭代器和生成器

### 练习答案
- `exercise1_tea.py` - 泡茶示例（基础协程和并发）
- `exercise2_downloader.py` - 异步下载器（并发下载）
- `exercise3_producer_consumer.py` - 生产者-消费者模式

## 运行示例

确保你已安装 Python 3.7 或更高版本：

```bash
python3 --version
```

运行任意示例：

```bash
# 基础示例
python3 example1_basic.py
python3 example2_tasks.py
python3 example3_context_manager.py
python3 example4_iterators.py

# 练习答案
python3 exercise1_tea.py
python3 exercise2_downloader.py
python3 exercise3_producer_consumer.py
```

## 预期输出

### example1_basic.py
演示同步代码需要 6 秒，异步代码只需 2 秒。

### example2_tasks.py
展示如何使用 `asyncio.create_task()` 并发获取多个用户的数据。

### example3_context_manager.py
演示 `async with` 语法用于资源管理（数据库连接）。

### example4_iterators.py
展示异步迭代器、生成器和推导式的用法。

### exercise1_tea.py
泡茶示例：并发烧水和洗茶壶，总耗时约 3 秒（而非 4 秒）。

### exercise2_downloader.py
并发下载 5 个文件，总耗时约等于最慢的那个文件的下载时间。

### exercise3_producer_consumer.py
生产者生产 10 个项目，3 个消费者并发处理。

## 学习建议

1. 先阅读主教程文档 `python_async_tutorial.md`
2. 按顺序运行基础示例（example1-4）
3. 尝试完成练习，然后对比答案
4. 修改示例代码，实验不同的参数和场景

## 常见问题

**Q: 为什么我的代码没有并发执行？**
A: 确保使用了 `asyncio.gather()` 或 `asyncio.create_task()`，而不是简单地连续 `await` 多个协程。

**Q: 什么时候使用异步编程？**
A: 当程序需要处理大量 I/O 操作（网络请求、文件读写、数据库查询）时。对于 CPU 密集型任务，考虑使用多进程。

**Q: 如何调试异步代码？**
A: 可以使用 `asyncio.run(main(), debug=True)` 启用调试模式，或使用 `logging` 模块记录异步操作。
