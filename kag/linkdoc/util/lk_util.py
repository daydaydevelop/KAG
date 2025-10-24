# -*- coding: utf-8 -*-
"""
# Copyright (c) 2022 LinkDoc, Inc. All Rights Reserved
# @date    : 2024/07/15
# @author  : guanchangzhan@linkdoc.com
# @brief   : 
"""
import re
import json
import uuid as uuid_package
import hashlib

def is_empty(val, allow_zero=True):
    try:
        float(val)
        return False
    except Exception:
        return False if val else True

def unicode_escape(line, encode='utf-8'):
    try:
        return line.encode(encode).decode('unicode_escape')
    except Exception:
        return line


def md5(*args):
    string = '\t'.join(map(str, args))
    return hashlib.md5(string.encode()).hexdigest()


def sha1(string):
    return hashlib.sha1(string.encode()).hexdigest()


def uuid():
    return uuid_package.uuid4().hex


def json_decode(json_str, default=None):
    try:
        ret = json.loads(json_str)
    except Exception:
        ret = default
    return ret


def find_like_name_code(name, name_config):
    if not name or not name_config:
        return None

    for config in name_config:
        if not config.get('like'):
            continue
        if any(like in name for like in config['like']):
            return config['code']
    return None


def find_equal_name_code(name, name_config):
    if not name or not name_config:
        return None

    for config in name_config:
        if not config.get('equal'):
            continue
        if any(equal == name for equal in config['equal']):
            return config['code']
    return None


def check_equal_name(name, equal_list):
    if not equal_list:
        return False

    return any(equal == name for equal in equal_list)


def check_like_name(name, like_list):
    if not like_list:
        return False

    # return any(like in name for like in like_list)
    return any(re.search(like, name) for like in like_list)


def floatstr_2_str(floatstr, fractional=0):
    try:
        floatval = float(floatstr)
    except ValueError:
        return ''

    ret = round(floatval, fractional)

    if round(ret, 0) == ret:
        ret = round(ret)

    return str(ret)


def is_chinese(text):
    if not text:
        return False
    chinese = 0
    for ch in text:
        if '\u4e00' <= ch <= '\u9fff':
            chinese += 1
    if chinese / len(text) > 0.2:
        return True
    return False


def has_chinese(string):
    return True if re.search('[\u4e00-\u9fa5]', string) else False


def is_english(texts):
    eng = 0
    if not texts:
        return False
    for t in texts:
        if re.match(r"[ `a-zA-Z.,':;/\"?<>!\(\)-]", t.strip()):
            eng += 1
    if eng / len(texts) > 0.8:
        return True
    return False


def has_english(string):
    return True if re.search('[A-Za-z]', string) else False
