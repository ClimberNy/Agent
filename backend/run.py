"""
开发服务器启动入口
"""
import os
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")  # 解决 torch + modelscope OMP 冲突

import uvicorn

if __name__ == "__main__":
    uvicorn.run("counseling_agent.main:app", host="0.0.0.0", port=8000, reload=True)
