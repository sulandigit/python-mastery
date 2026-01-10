"""
示例 2: 创建和管理任务
演示 asyncio.create_task() 的使用
"""

import asyncio


async def fetch_user(user_id):
    """模拟从 API 获取用户数据"""
    print(f"开始获取用户 {user_id} 的数据...")
    await asyncio.sleep(1)  # 模拟网络延迟
    return {"id": user_id, "name": f"用户{user_id}", "email": f"user{user_id}@example.com"}


async def fetch_user_posts(user_id):
    """模拟获取用户的帖子"""
    print(f"开始获取用户 {user_id} 的帖子...")
    await asyncio.sleep(1.5)
    return [f"帖子{i}" for i in range(1, 4)]


async def fetch_user_profile(user_id):
    """获取用户的完整资料（用户信息 + 帖子）"""
    # 并发获取用户信息和帖子
    user_task = asyncio.create_task(fetch_user(user_id))
    posts_task = asyncio.create_task(fetch_user_posts(user_id))
    
    # 可以在这里做其他事情
    print(f"正在为用户 {user_id} 准备数据...")
    
    # 等待两个任务完成
    user = await user_task
    posts = await posts_task
    
    return {"user": user, "posts": posts}


async def main():
    import time
    start = time.time()
    
    # 获取多个用户的资料
    tasks = [
        asyncio.create_task(fetch_user_profile(i))
        for i in range(1, 4)
    ]
    
    profiles = await asyncio.gather(*tasks)
    
    print("\n=== 获取的用户资料 ===")
    for profile in profiles:
        user = profile["user"]
        posts = profile["posts"]
        print(f"用户: {user['name']}, 邮箱: {user['email']}")
        print(f"  帖子: {', '.join(posts)}")
    
    print(f"\n总耗时: {time.time() - start:.2f}秒")


if __name__ == "__main__":
    asyncio.run(main())
