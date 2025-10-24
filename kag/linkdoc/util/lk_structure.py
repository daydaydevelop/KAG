# -*- coding: utf-8 -*-
"""
# Copyright (c) 2022 LinkDoc, Inc. All Rights Reserved
# @date    : 2022/09/23
# @author  : guanchangzhan@linkdoc.com
# @brief   : 
"""

def dictlist_2_list_by_column(dictlist, column):
    """
    dictlist = [{'name': '高', 'amount': 1}, {'name': '低', 'amount': 2}]
    column = 'name'
    ret = ['低', '高']
    """
    ret = list()
    for row in dictlist:
        value = get_key_or_property(row, column)
        if value not in ret:
            ret.append(value)

    return ret


def kvdict_2_list_with_kvcolumn(dict_kv, k_column, v_column):
    """
    dictlist = {'高': 1, '低': 2}
    k_column = 'name'
    v_column = 'amount'
    ret = [{'name': '高', 'amount': 1}, {'name': '低', 'amount': 2}]
    """
    ret = list()
    for k, v in dict_kv.items():
        ret.append({k_column: k, v_column: v})
    return ret


def list_2_dict_by_column(res, column):
    """
    res = [{'name': '高', 'amount': 1}, {'name': '低', 'amount': 2}]
    column = 'name'
    ret = {'高': {'name': '高', 'amount': 1}, '低': {'name': '低', 'amount': 2}}
    """
    ret = {}
    for row in res:
        ret[get_key_or_property(row, column)] = row
    return ret


def list_2_listdict_by_column(res, column):
    """
    res = [{'name': '高', 'amount': 1}, {'name': '低', 'amount': 2}]
    column = 'name'
    ret = {'高': [{'name': '高', 'amount': 1}], '低': [{'name': '低', 'amount': 2}]}
    """
    ret = {}

    for row in res:
        key = get_key_or_property(row, column)
        if key not in ret:
            ret[key] = list()

        ret[key].append(row)

    return ret


def get_key_or_property(row, key, default=None):
    if not row:
        return default
    if isinstance(row, dict):
        return row.get(key, default)
    else:
        return getattr(row, key, default)


def set_key_or_property(row, key, value):
    if isinstance(row, dict):
        row[key] = value
    else:
        setattr(row, key, value)


def get_value(row, key, default=''):
    if not row:
        return default
    if isinstance(row, dict):
        return row.get(key, default)
    else:
        return getattr(row, key, default)


def list_2_kvdict_by_kvcolumn(res, k_column, v_column):
    """
    res = [{'name': '高', 'amount': 1}, {'name': '低', 'amount': 2}]
    k_column = 'name'
    v_column = 'amount'
    ret = {'高': 1, '低': 2}
    """
    ret = {}
    for row in res:
        ret[get_key_or_property(row, k_column)] = get_key_or_property(row, v_column)
    return ret


def get_first_element(res):
    if not res:
        return None

    if isinstance(res, list):
        return res[0]
    else:
        for value in res.values():
            return value


def same_property_value(this, that, key, allow_empty=False):
    this_value = get_key_or_property(this, key)
    that_value = get_key_or_property(that, key)

    if not allow_empty and not this_value and this_value != 0:
        return False

    return this_value and this_value == that_value
