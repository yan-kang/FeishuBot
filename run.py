#!/usr/bin/env python3
"""FeishuBot 启动脚本"""

import asyncio
import sys
import os

# 添加项目根目录到路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from src.bot import main

if __name__ == "__main__":
    asyncio.run(main())
