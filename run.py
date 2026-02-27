#!/usr/bin/env python3
"""FeishuBot 启动脚本"""

import asyncio
import sys
import os

# 添加 src 到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from bot import main

if __name__ == "__main__":
    asyncio.run(main())
