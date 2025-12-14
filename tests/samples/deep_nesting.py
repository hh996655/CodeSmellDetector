#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试文件: 过深嵌套 (Deep Nesting)
这个文件包含超过 4 层嵌套的代码，应该被检测为 Deep Nesting
"""


def process_data(data):
    """处理数据的函数，包含过深嵌套"""
    result = []

    # 第 1 层
    for item in data:
        # 第 2 层
        if item and 'type' in item:
            # 第 3 层
            if item['type'] == 'user':
                # 第 4 层
                if 'details' in item:
                    # 第 5 层 - 超过阈值
                    if 'address' in item['details']:
                        # 第 6 层
                        address = item['details']['address']
                        if address and 'city' in address:
                            # 第 7 层
                            if address['city'] == 'Beijing':
                                result.append(item)

    return result


def another_nested_function():
    """另一个包含过深嵌套的函数"""
    x = 10

    # 第 1 层
    if x > 5:
        # 第 2 层
        for i in range(5):
            # 第 3 层
            while i < 3:
                # 第 4 层
                try:
                    # 第 5 层
                    if i % 2 == 0:
                        print(f"处理偶数: {i}")
                    else:
                        print(f"处理奇数: {i}")
                except Exception as e:
                    print(f"错误: {e}")
                finally:
                    i += 1


def normal_nesting():
    """正常嵌套深度的函数（不超过 4 层）"""
    # 第 1 层
    for i in range(10):
        # 第 2 层
        if i % 2 == 0:
            # 第 3 层
            for j in range(i):
                # 第 4 层
                if j % 3 == 0:
                    print(f"i={i}, j={j}")

    # 正常，没有超过阈值
    return True
