import heapq
import json


class Node:
    def __init__(self, char=None, freq=0, left=None, right=None):
        self.char = char
        self.freq = freq
        self.left = left
        self.right = right

    # برای اینکه heapq بتواند گره‌ها را بر اساس فراوانی مقایسه کند
    def __lt__(self, other):
        return self.freq < other.freq


# ۱. ساخت درخت هافمن با Min-Heap (ساختار داده استاندارد heapq)
def build_tree(freq):
    heap = [Node(ch, f) for ch, f in freq.items()]
    heapq.heapify(heap)

    while len(heap) > 1:
        left = heapq.heappop(heap)
        right = heapq.heappop(heap)
        merged = Node(None, left.freq + right.freq, left, right)
        heapq.heappush(heap, merged)

    return heap[0]


# ۲. استخراج کد دودویی هر کاراکتر از روی درخت (چپ = 0، راست = 1)
def build_codes(node, prefix="", codes=None):
    if codes is None:
        codes = {}

    if node.char is not None:  # گره برگ است
        codes[node.char] = prefix or "0"  # حالت تک‌کاراکتر
        return codes

    build_codes(node.left, prefix + "0", codes)
    build_codes(node.right, prefix + "1", codes)
    return codes


# ۳. فشرده‌سازی متن و محاسبه کاهش حجم (با و بدون سربار)
def huffman_encode(text):
    if not text:
        return "", None, {}, {}

    # شمارش فراوانی هر کاراکتر
    freq = {}
    for ch in text:
        freq[ch] = freq.get(ch, 0) + 1

    root = build_tree(freq)
    codes = build_codes(root)
    encoded_bits = "".join(codes[ch] for ch in text)

    # محاسبه حجم‌ها بر حسب بیت (هر کاراکتر عادی = 8 بیت)
    original_bits = len(text) * 8
    data_bits = len(encoded_bits)
    overhead_bits = len(json.dumps(freq)) * 8  # سربار ذخیره جدول فراوانی برای بازسازی
    total_bits = data_bits + overhead_bits

    stats = {
        "original_bits": original_bits,
        "data_bits": data_bits,
        "overhead_bits": overhead_bits,
        "total_bits": total_bits,
        "reduction_raw": (original_bits - data_bits) / original_bits * 100,
        "reduction_with_overhead": (original_bits - total_bits) / original_bits * 100,
    }
    return encoded_bits, root, codes, stats


# ۴. بازسازی رشته اولیه از روی بیت‌ها و درخت
def huffman_decode(encoded_bits, root):
    if not encoded_bits or root is None:
        return ""

    # حالت خاص: متن فقط از یک کاراکتر تشکیل شده باشد
    if root.left is None and root.right is None:
        return root.char * len(encoded_bits)

    result = []
    node = root
    for bit in encoded_bits:
        node = node.left if bit == "0" else node.right
        if node.char is not None:
            result.append(node.char)
            node = root

    return "".join(result)


if __name__ == "__main__":
    tests = {
        "Project Example": "AAAAAAAABBBBBCCDDDE",
        "Long & Skewed":   "A" * 500 + "B" * 200 + "C" * 50 + "D" * 10,
        "Uniform":         "ABCDEFGHIJKLMNOPQRSTUVWXYZ" * 20,
        "Short String":    "HELLO",
    }

    for name, text in tests.items():
        bits, root, codes, s = huffman_encode(text)
        restored = huffman_decode(bits, root)
        assert restored == text, f"Error in {name}"

        print(f"\n--- {name} ---")
        if len(codes) <= 6:
            print("Codes:", codes)
        print(f"Original: {s['original_bits']} bits | Encoded: {s['data_bits']} bits | Overhead: {s['overhead_bits']} bits")
        print(f"Reduction (raw): {s['reduction_raw']:.1f}% | Reduction (with overhead): {s['reduction_with_overhead']:.1f}%")