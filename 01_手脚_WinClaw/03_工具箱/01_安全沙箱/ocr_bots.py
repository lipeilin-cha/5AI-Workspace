from paddleocr import PaddleOCR
import sys

ocr = PaddleOCR(lang='ch')

images = [
    r"C:\Users\Administrator\AppData\Roaming\winclaw\.openclaw\media\inbound\image---2d286269-7b70-4638-a07e-cacd862da8dd.png",
    r"C:\Users\Administrator\AppData\Roaming\winclaw\.openclaw\media\inbound\image---b2e730eb-a1f1-4902-881c-51d38c42a1f7.png",
    r"C:\Users\Administrator\AppData\Roaming\winclaw\.openclaw\media\inbound\image---7f19d96c-1032-4d2c-816f-a4eb58afb023.png",
    r"C:\Users\Administrator\AppData\Roaming\winclaw\.openclaw\media\inbound\image---cecf0750-170f-47f0-9bbf-8b7b09eaf3ac.png",
]

for i, img in enumerate(images):
    print(f"\n=== IMAGE {i+2} ===")
    result = ocr.ocr(img)
    for line in result[0]:
        print(line[1][0])
