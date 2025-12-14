#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试文件: 神奇数字 (Magic Number)
这个文件包含未命名的数字常量，应该被检测为 Magic Number
"""


def calculate_tax(amount):
    """计算税款的函数，包含多个神奇数字"""
    # 税率 0.2（20%）- 神奇数字
    tax_rate = 0.2
    tax = amount * tax_rate

    # 免税额度 5000 - 神奇数字
    if amount > 5000:
        # 额外税率 0.1（10%）- 神奇数字
        additional_tax = (amount - 5000) * 0.1
        tax += additional_tax

    # 最高税额 20000 - 神奇数字
    if tax > 20000:
        tax = 20000

    return tax


def calculate_shipping_cost(weight, distance):
    """计算运费的函数，包含神奇数字"""
    # 基础运费 10 - 神奇数字
    base_cost = 10

    # 每公斤费率 2.5 - 神奇数字
    weight_cost = weight * 2.5

    # 每公里费率 0.15 - 神奇数字
    distance_cost = distance * 0.15

    # 偏远地区附加费 50 - 神奇数字
    if distance > 500:
        distance_cost += 50

    total_cost = base_cost + weight_cost + distance_cost

    # 最低运费 15 - 神奇数字
    if total_cost < 15:
        total_cost = 15

    return total_cost


def function_with_allowed_numbers():
    """包含允许数字的函数（-1, 0, 1 不被视为神奇数字）"""
    # 这些数字是允许的，不会被检测为神奇数字
    for i in range(10):  # 10 是神奇数字吗？默认阈值不排除 10
        if i == 0:
            print("零")
        elif i == 1:
            print("一")
        elif i == -1:
            print("负一")

    # 空列表检查
    items = []
    if len(items) == 0:
        print("空列表")

    # 索引访问
    if len(items) > 0:
        first_item = items[0]  # 0 是允许的


def function_with_docstring_numbers():
    """包含文档字符串中数字的函数（这些不应该被检测）"""
    """
    这是一个文档字符串，包含数字:
    - 最大长度: 100
    - 超时时间: 5 秒
    """
    pass


# 定义的常量（不被视为神奇数字）
MAX_RETRY = 3
TIMEOUT_SECONDS = 10
PI = 3.1415926535
