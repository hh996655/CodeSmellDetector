#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试文件: 过长参数列表 (Long Parameter List)
这个文件包含超过 5 个参数的函数，应该被检测为 Long Parameter List
"""


def create_user_with_many_params(
    username, email, password, first_name, last_name,
    age, gender, address, phone, role
):
    """创建用户的函数，包含 10 个参数（超过阈值 5 个）"""
    user = {
        'username': username,
        'email': email,
        'password': password,
        'first_name': first_name,
        'last_name': last_name,
        'age': age,
        'gender': gender,
        'address': address,
        'phone': phone,
        'role': role
    }
    return user


def another_long_param_function(
    a, b, c, d, e, f, g, h
):
    """另一个长参数列表的函数（8 个参数）"""
    total = a + b + c + d + e + f + g + h
    average = total / 8
    return {
        'total': total,
        'average': average,
        'params': [a, b, c, d, e, f, g, h]
    }


def function_with_opt_params(
    required1, required2,
    opt1=None, opt2=None, opt3=None, opt4=None, opt5=None
):
    """包含多个可选参数的函数"""
    result = {
        'required1': required1,
        'required2': required2
    }

    if opt1 is not None:
        result['opt1'] = opt1
    if opt2 is not None:
        result['opt2'] = opt2
    if opt3 is not None:
        result['opt3'] = opt3
    if opt4 is not None:
        result['opt4'] = opt4
    if opt5 is not None:
        result['opt5'] = opt5

    return result


def normal_parameter_function(a, b, c):
    """正常参数数量的函数（3 个参数）"""
    return a * b + c


def function_with_kwargs(**kwargs):
    """使用关键字参数的函数（不被视为过长参数列表）"""
    return kwargs
