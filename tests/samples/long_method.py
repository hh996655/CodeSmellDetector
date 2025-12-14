#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试文件: 过长函数 (Long Method)
这个文件包含一个超过 50 行的函数，应该被检测为 Long Method (high)
"""


def calculate_complex_report(data):
    """一个过长的函数，包含超过 50 行代码"""
    # 初始化变量
    result = []
    total = 0
    count = 0
    averages = {}

    # 第一步：处理输入数据
    for item in data:
        if not item or 'value' not in item:
            continue

        count += 1
        value = item['value']
        total += value

        # 按类别分组
        category = item.get('category', 'unknown')
        if category not in averages:
            averages[category] = {'sum': 0, 'count': 0}
        averages[category]['sum'] += value
        averages[category]['count'] += 1

    # 第二步：计算平均值
    overall_average = total / count if count > 0 else 0

    for category, stats in averages.items():
        stats['average'] = stats['sum'] / stats['count'] if stats['count'] > 0 else 0

    # 第三步：生成报告
    report = {
        'summary': {
            'total_items': count,
            'total_value': total,
            'overall_average': overall_average
        },
        'category_details': averages,
        'trends': []
    }

    # 第四步：分析趋势
    if count > 1:
        sorted_data = sorted(data, key=lambda x: x.get('timestamp', 0))
        first_value = sorted_data[0]['value']
        last_value = sorted_data[-1]['value']
        trend = 'up' if last_value > first_value else 'down' if last_value < first_value else 'stable'

        report['trends'].append({
            'period': 'overall',
            'trend': trend,
            'change': last_value - first_value,
            'percentage_change': ((last_value - first_value) / first_value * 100) if first_value != 0 else 0
        })

    # 第五步：添加额外的统计信息
    if count > 0:
        values = [item['value'] for item in data if item and 'value' in item]
        report['summary']['min_value'] = min(values)
        report['summary']['max_value'] = max(values)
        report['summary']['median'] = sorted(values)[count // 2]

    # 第六步：验证报告
    if report['summary']['total_items'] != count:
        raise ValueError("报告统计错误")

    # 返回最终报告
    return report


# 这个函数也很长，但没有上面的函数长
def another_long_function(x, y, z):
    """另一个较长的函数"""
    result = 0

    for i in range(x):
        for j in range(y):
            for k in range(z):
                result += i * j * k

    # 做一些额外的计算
    temp = []
    for num in range(100):
        if num % 2 == 0:
            temp.append(num * num)
        else:
            temp.append(num * 3)

    # 更多的代码
    final_result = result
    for item in temp:
        final_result += item

    return final_result


# 正常长度的函数
def normal_function():
    """正常长度的函数"""
    return "Hello, World!"
