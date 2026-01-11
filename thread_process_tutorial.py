"""
Python 线程(Thread)与进程(Process)使用教程
==========================================

- 线程: 适合I/O密集型任务，共享内存，受GIL限制
- 进程: 适合CPU密集型任务，独立内存空间，可利用多核
"""

import threading
import multiprocessing
import time
import os
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor


# ============================================
# 第一部分: 线程 (Threading)
# ============================================

print("=" * 60)
print("第一部分: 线程 (Threading)")
print("=" * 60)


# --------------------------------------------
# 1. 创建线程的基本方式
# --------------------------------------------

def simple_task(name: str, delay: float):
    """简单的任务函数"""
    print(f"线程 {name} 开始执行 (线程ID: {threading.current_thread().ident})")
    time.sleep(delay)
    print(f"线程 {name} 执行完毕")


def demo_basic_thread():
    """演示基础线程创建"""
    print("\n--- 基础线程创建 ---")
    
    # 方式1: 通过函数创建
    thread1 = threading.Thread(target=simple_task, args=("Thread-1", 1))
    thread2 = threading.Thread(target=simple_task, args=("Thread-2", 1))
    
    start = time.time()
    thread1.start()
    thread2.start()
    
    # 等待线程完成
    thread1.join()
    thread2.join()
    
    print(f"两个线程并行执行耗时: {time.time() - start:.2f}秒")


# --------------------------------------------
# 2. 通过继承 Thread 类创建线程
# --------------------------------------------

class MyThread(threading.Thread):
    """继承Thread类创建自定义线程"""
    
    def __init__(self, name: str, count: int):
        super().__init__()
        self.name = name
        self.count = count
        self.result = None
    
    def run(self):
        """线程执行的代码"""
        total = 0
        for i in range(self.count):
            total += i
        self.result = total
        print(f"{self.name} 计算结果: {total}")


def demo_thread_class():
    """演示继承Thread类"""
    print("\n--- 继承Thread类创建线程 ---")
    
    thread = MyThread("计算线程", 1000000)
    thread.start()
    thread.join()
    print(f"获取结果: {thread.result}")


# --------------------------------------------
# 3. 线程同步 - Lock
# --------------------------------------------

counter = 0
lock = threading.Lock()


def increment_with_lock():
    """使用锁保护共享变量"""
    global counter
    for _ in range(100000):
        with lock:  # 使用上下文管理器自动获取和释放锁
            counter += 1


def increment_without_lock():
    """不使用锁(可能出现竞态条件)"""
    global counter
    for _ in range(100000):
        counter += 1


def demo_lock():
    """演示线程锁"""
    print("\n--- 线程锁演示 ---")
    
    global counter
    
    # 不使用锁
    counter = 0
    threads = [threading.Thread(target=increment_without_lock) for _ in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    print(f"不使用锁的结果: {counter} (期望: 500000)")
    
    # 使用锁
    counter = 0
    threads = [threading.Thread(target=increment_with_lock) for _ in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    print(f"使用锁的结果: {counter} (期望: 500000)")


# --------------------------------------------
# 4. 线程同步 - Event
# --------------------------------------------

def waiter(event: threading.Event, name: str):
    """等待事件的线程"""
    print(f"{name} 正在等待事件...")
    event.wait()  # 阻塞直到事件被设置
    print(f"{name} 收到事件，继续执行")


def demo_event():
    """演示线程事件"""
    print("\n--- 线程事件演示 ---")
    
    event = threading.Event()
    
    threads = [threading.Thread(target=waiter, args=(event, f"等待者-{i}")) 
               for i in range(3)]
    
    for t in threads:
        t.start()
    
    time.sleep(1)
    print("主线程: 设置事件!")
    event.set()  # 唤醒所有等待的线程
    
    for t in threads:
        t.join()


# --------------------------------------------
# 5. 线程池
# --------------------------------------------

def task_for_pool(n: int) -> int:
    """线程池任务"""
    time.sleep(0.2)
    return n * n


def demo_thread_pool():
    """演示线程池"""
    print("\n--- 线程池演示 ---")
    
    with ThreadPoolExecutor(max_workers=4) as executor:
        # 方式1: submit 提交单个任务
        future = executor.submit(task_for_pool, 5)
        print(f"submit结果: {future.result()}")
        
        # 方式2: map 批量提交
        results = list(executor.map(task_for_pool, range(10)))
        print(f"map结果: {results}")


# ============================================
# 第二部分: 进程 (Multiprocessing)
# ============================================

print("\n" + "=" * 60)
print("第二部分: 进程 (Multiprocessing)")
print("=" * 60)


# --------------------------------------------
# 6. 创建进程的基本方式
# --------------------------------------------

def process_task(name: str):
    """进程任务函数"""
    pid = os.getpid()
    print(f"进程 {name} 开始执行 (PID: {pid})")
    time.sleep(1)
    print(f"进程 {name} 执行完毕")


def demo_basic_process():
    """演示基础进程创建"""
    print("\n--- 基础进程创建 ---")
    
    print(f"主进程 PID: {os.getpid()}")
    
    process1 = multiprocessing.Process(target=process_task, args=("Process-1",))
    process2 = multiprocessing.Process(target=process_task, args=("Process-2",))
    
    start = time.time()
    process1.start()
    process2.start()
    
    process1.join()
    process2.join()
    
    print(f"两个进程并行执行耗时: {time.time() - start:.2f}秒")


# --------------------------------------------
# 7. 进程间通信 - Queue
# --------------------------------------------

def producer(queue: multiprocessing.Queue, items: list):
    """生产者进程"""
    for item in items:
        print(f"生产: {item}")
        queue.put(item)
        time.sleep(0.1)
    queue.put(None)  # 发送结束信号


def consumer(queue: multiprocessing.Queue):
    """消费者进程"""
    while True:
        item = queue.get()
        if item is None:
            break
        print(f"消费: {item}")


def demo_process_queue():
    """演示进程队列"""
    print("\n--- 进程队列通信演示 ---")
    
    queue = multiprocessing.Queue()
    
    prod = multiprocessing.Process(target=producer, args=(queue, [1, 2, 3, 4, 5]))
    cons = multiprocessing.Process(target=consumer, args=(queue,))
    
    prod.start()
    cons.start()
    
    prod.join()
    cons.join()


# --------------------------------------------
# 8. 进程间通信 - Pipe
# --------------------------------------------

def pipe_sender(conn):
    """管道发送端"""
    messages = ["Hello", "World", "END"]
    for msg in messages:
        print(f"发送: {msg}")
        conn.send(msg)
        time.sleep(0.2)
    conn.close()


def pipe_receiver(conn):
    """管道接收端"""
    while True:
        msg = conn.recv()
        print(f"接收: {msg}")
        if msg == "END":
            break
    conn.close()


def demo_pipe():
    """演示管道通信"""
    print("\n--- 管道通信演示 ---")
    
    parent_conn, child_conn = multiprocessing.Pipe()
    
    sender = multiprocessing.Process(target=pipe_sender, args=(parent_conn,))
    receiver = multiprocessing.Process(target=pipe_receiver, args=(child_conn,))
    
    sender.start()
    receiver.start()
    
    sender.join()
    receiver.join()


# --------------------------------------------
# 9. 共享内存 - Value 和 Array
# --------------------------------------------

def modify_shared_value(val, arr):
    """修改共享内存"""
    val.value = 100
    for i in range(len(arr)):
        arr[i] = arr[i] * 2


def demo_shared_memory():
    """演示共享内存"""
    print("\n--- 共享内存演示 ---")
    
    # 创建共享值和数组
    shared_value = multiprocessing.Value('i', 0)  # 'i'表示整数
    shared_array = multiprocessing.Array('i', [1, 2, 3, 4, 5])
    
    print(f"修改前: value={shared_value.value}, array={list(shared_array)}")
    
    p = multiprocessing.Process(target=modify_shared_value, 
                                args=(shared_value, shared_array))
    p.start()
    p.join()
    
    print(f"修改后: value={shared_value.value}, array={list(shared_array)}")


# --------------------------------------------
# 10. 进程池
# --------------------------------------------

def cpu_bound_task(n: int) -> int:
    """CPU密集型任务"""
    result = 0
    for i in range(n):
        result += i * i
    return result


def demo_process_pool():
    """演示进程池"""
    print("\n--- 进程池演示 ---")
    
    with ProcessPoolExecutor(max_workers=4) as executor:
        # map 方式批量提交
        numbers = [1000000, 2000000, 3000000, 4000000]
        start = time.time()
        results = list(executor.map(cpu_bound_task, numbers))
        print(f"进程池执行耗时: {time.time() - start:.2f}秒")
        print(f"结果数量: {len(results)}")


# ============================================
# 第三部分: 对比演示
# ============================================

print("\n" + "=" * 60)
print("第三部分: 线程 vs 进程 对比")
print("=" * 60)


def cpu_work(n):
    """CPU密集型工作"""
    total = 0
    for i in range(n):
        total += i ** 2
    return total


def demo_comparison():
    """对比线程和进程在CPU密集型任务上的表现"""
    print("\n--- CPU密集型任务对比 ---")
    
    work_size = 5000000
    
    # 单线程
    start = time.time()
    cpu_work(work_size)
    print(f"单线程执行耗时: {time.time() - start:.2f}秒")
    
    # 多线程 (受GIL限制)
    start = time.time()
    threads = [threading.Thread(target=cpu_work, args=(work_size // 2,)) 
               for _ in range(2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    print(f"2线程执行耗时: {time.time() - start:.2f}秒 (受GIL限制)")
    
    # 多进程 (绕过GIL)
    start = time.time()
    processes = [multiprocessing.Process(target=cpu_work, args=(work_size // 2,)) 
                 for _ in range(2)]
    for p in processes:
        p.start()
    for p in processes:
        p.join()
    print(f"2进程执行耗时: {time.time() - start:.2f}秒 (绕过GIL)")


# ============================================
# 主程序
# ============================================

def main():
    """运行所有演示"""
    # 线程演示
    demo_basic_thread()
    demo_thread_class()
    demo_lock()
    demo_event()
    demo_thread_pool()
    
    # 进程演示
    demo_basic_process()
    demo_process_queue()
    demo_pipe()
    demo_shared_memory()
    demo_process_pool()
    
    # 对比演示
    demo_comparison()
    
    print("\n" + "=" * 60)
    print("线程与进程教程演示完成!")
    print("=" * 60)
    print("\n总结:")
    print("- 线程: 轻量级，共享内存，适合I/O密集型任务")
    print("- 进程: 独立内存，可利用多核，适合CPU密集型任务")
    print("- GIL: Python全局解释器锁，限制多线程CPU并行")


if __name__ == "__main__":
    main()
