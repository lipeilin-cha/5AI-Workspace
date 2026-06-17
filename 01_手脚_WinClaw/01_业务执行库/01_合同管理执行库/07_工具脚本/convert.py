import sys
sys.stdout.reconfigure(encoding='utf-8')
import json

# Call the win_document_convert tool via printing the instruction
print("READY_FOR_CONVERT")
print(json.dumps({
    "input_path": "D:\\4bendiku\\合同管理库\\2022年雄安北排合同汇总.md",
    "output_format": "docx",
    "output_name": "2022年雄安北排合同汇总表"
}, ensure_ascii=False))
