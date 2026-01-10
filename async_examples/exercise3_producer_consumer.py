"""
练习答案: 异步生产者-消费者模式
演示使用 asyncio.Queue 进行任务分发
"""

import asyncio


async def producer(queue, n):
    """
    生产者：生产 n 个项目放入队列
    """
    for i in range(n):
        item = f"项目{i+1}"
        await queue.put(item)
        print(f"生产: {item}")
        await asyncio.sleep(0.5)
    
    print("生产完成")


async def consumer(queue, consumer_id):
    """
    消费者：从队列中取出项目并处理
    """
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


if __name__ == "__main__":
    asyncio.run(main())
