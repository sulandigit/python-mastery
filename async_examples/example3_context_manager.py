"""
示例 3: 异步上下文管理器
演示 async with 的使用
"""

import asyncio
from contextlib import asynccontextmanager


class AsyncDatabase:
    """异步数据库连接模拟"""
    
    def __init__(self, db_name):
        self.db_name = db_name
        self.connected = False
    
    async def __aenter__(self):
        print(f"正在连接到数据库 '{self.db_name}'...")
        await asyncio.sleep(1)  # 模拟连接延迟
        self.connected = True
        print(f"数据库 '{self.db_name}' 已连接")
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        print(f"正在关闭数据库 '{self.db_name}'...")
        await asyncio.sleep(0.5)  # 模拟关闭延迟
        self.connected = False
        print(f"数据库 '{self.db_name}' 已关闭")
    
    async def query(self, sql):
        """执行查询"""
        if not self.connected:
            raise RuntimeError("数据库未连接")
        
        print(f"  执行查询: {sql}")
        await asyncio.sleep(0.5)
        return [
            {"id": 1, "name": "张三", "age": 25},
            {"id": 2, "name": "李四", "age": 30}
        ]
    
    async def insert(self, table, data):
        """插入数据"""
        if not self.connected:
            raise RuntimeError("数据库未连接")
        
        print(f"  插入数据到 {table}: {data}")
        await asyncio.sleep(0.3)
        return True


@asynccontextmanager
async def async_timer(name):
    """异步计时器上下文管理器"""
    import time
    print(f"\n[{name}] 开始")
    start = time.time()
    try:
        yield
    finally:
        elapsed = time.time() - start
        print(f"[{name}] 完成，耗时 {elapsed:.2f}秒")


async def database_operations():
    """执行数据库操作"""
    async with async_timer("数据库操作"):
        async with AsyncDatabase("user_db") as db:
            # 查询数据
            users = await db.query("SELECT * FROM users")
            print(f"  查询结果: {len(users)} 条记录")
            for user in users:
                print(f"    - {user['name']}, {user['age']}岁")
            
            # 插入数据
            await db.insert("users", {"name": "王五", "age": 28})


async def multiple_databases():
    """并发操作多个数据库"""
    async with async_timer("多数据库操作"):
        # 并发连接和操作多个数据库
        async with AsyncDatabase("db1") as db1, \
                   AsyncDatabase("db2") as db2:
            
            # 并发执行查询
            results = await asyncio.gather(
                db1.query("SELECT * FROM users"),
                db2.query("SELECT * FROM products")
            )
            
            print(f"  从 db1 获取 {len(results[0])} 条记录")
            print(f"  从 db2 获取 {len(results[1])} 条记录")


async def main():
    print("=== 示例 1: 基本数据库操作 ===")
    await database_operations()
    
    print("\n=== 示例 2: 多数据库并发操作 ===")
    await multiple_databases()


if __name__ == "__main__":
    asyncio.run(main())
