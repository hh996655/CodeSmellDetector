#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试文件: 重复代码块 (Duplicate Code)
这个文件包含相似的代码块，应该被检测为 Duplicate Code
"""


def process_user_data_v1(users):
    """处理用户数据版本 1"""
    result = []

    for user in users:
        if not user:
            continue

        # 提取用户信息
        user_info = {
            'id': user.get('id', ''),
            'name': user.get('name', ''),
            'email': user.get('email', ''),
            'age': user.get('age', 0),
            'gender': user.get('gender', 'unknown'),
            'created_at': user.get('created_at', ''),
            'updated_at': user.get('updated_at', ''),
            'status': user.get('status', 'active')
        }

        # 验证邮箱格式
        if '@' not in user_info['email']:
            user_info['email'] = ''

        # 验证年龄范围
        if user_info['age'] < 0 or user_info['age'] > 150:
            user_info['age'] = 0

        result.append(user_info)

    return result


def process_user_data_v2(users):
    """处理用户数据版本 2 - 与版本 1 有很多重复代码"""
    output = []

    for user in users:
        if not user:
            continue

        # 提取用户信息 - 与版本 1 几乎相同
        user_info = {
            'id': user.get('id', ''),
            'name': user.get('name', ''),
            'email': user.get('email', ''),
            'age': user.get('age', 0),
            'gender': user.get('gender', 'unknown'),
            'created_at': user.get('created_at', ''),
            'updated_at': user.get('updated_at', ''),
            'status': user.get('status', 'active')
        }

        # 验证邮箱格式 - 与版本 1 完全相同
        if '@' not in user_info['email']:
            user_info['email'] = ''

        # 验证年龄范围 - 与版本 1 完全相同
        if user_info['age'] < 0 or user_info['age'] > 150:
            user_info['age'] = 0

        # 新增的功能 - 这部分是唯一的
        if user_info['status'] == 'inactive':
            user_info['last_login'] = 'never'

        output.append(user_info)

    return output


def calculate_statistics_v1(data):
    """计算统计信息版本 1"""
    if not data:
        return {
            'count': 0,
            'total': 0,
            'average': 0,
            'min': 0,
            'max': 0
        }

    count = len(data)
    total = sum(data)
    average = total / count
    min_val = min(data)
    max_val = max(data)

    return {
        'count': count,
        'total': total,
        'average': average,
        'min': min_val,
        'max': max_val
    }


def calculate_statistics_v2(data):
    """计算统计信息版本 2 - 与版本 1 重复"""
    if not data:
        return {
            'count': 0,
            'total': 0,
            'average': 0,
            'minimum': 0,  # 这里改了名字
            'maximum': 0   # 这里改了名字
        }

    # 下面的代码与版本 1 几乎完全相同
    count = len(data)
    total = sum(data)
    average = total / count
    min_val = min(data)
    max_val = max(data)

    return {
        'count': count,
        'total': total,
        'average': average,
        'minimum': min_val,  # 这里改了名字
        'maximum': max_val   # 这里改了名字
    }


def normal_unique_functions():
    """正常的、不重复的函数"""
    def add(a, b):
        return a + b

    def subtract(a, b):
        return a - b

    def multiply(a, b):
        return a * b

    return add, subtract, multiply
