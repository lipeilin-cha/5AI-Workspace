import os

dirs = [
    "D:/4bendiku/contract-shadow",
    "D:/4bendiku/purchase-shadow", 
    "D:/4bendiku/reality-checker",
    "D:/4bendiku/采购管理库/01_供应商库",
    "D:/4bendiku/采购管理库/02_采购订单",
    "D:/4bendiku/采购管理库/03_比价记录",
    "D:/4bendiku/采购管理库/04_库存数据",
    "D:/4bendiku/投标管理库/01_招标文件",
    "D:/4bendiku/投标管理库/02_投标方案",
    "D:/4bendiku/投标管理库/03_竞对分析",
    "D:/4bendiku/投标管理库/04_报价模型",
    "D:/4bendiku/经营分析库/memory",
    "D:/4bendiku/经营分析库/MEMORY.md",
    "D:/4bendiku/经营分析库/HEARTBEAT.md",
]

for d in dirs:
    exists = os.path.exists(d)
    print(f"{'✅' if exists else '❌'} {d}")
