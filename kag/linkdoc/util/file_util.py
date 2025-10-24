# -*- coding: utf-8 -*-
"""
# Copyright (c) 2022 LinkDoc, Inc. All Rights Reserved
# @date    : 2024/11/10
# @author  : guanchangzhan@linkdoc.com
# @brief   :
"""
import os
import hashlib

class FileUtil(object):
    DEFAULT_CHUNK_SIZE = 2 * 2 ** 20  # default chunk size is 2 MB.

    @classmethod
    def file_put_contents(cls, filename, content, mode='w'):
        save_dir = os.path.split(filename)[0]
        if not os.path.exists(save_dir):
            os.makedirs(save_dir, exist_ok=True)

        with open(filename, mode) as f:
            f.write(content)

        return filename

    @classmethod
    def file_size(cls, file_size, file_unit='MB'):
        file_unit = file_unit.upper()
        if file_unit == 'KB':
            file_size = file_size / 1024
        if file_unit == 'MB':
            file_size = file_size / 1024 / 1024
        elif file_unit == 'GB':
            file_size = file_size / 1024 / 1024 / 1024

        return "{:.2f}".format(file_size)

    @classmethod
    def md5(cls, local_path, chunk_size=DEFAULT_CHUNK_SIZE):
        hash_md5 = hashlib.md5()

        with open(local_path, "rb") as f:
            for chunk in iter(lambda: f.read(chunk_size), b""):
                hash_md5.update(chunk)

        return hash_md5.hexdigest()

    @classmethod
    def file_get_contents(cls, local_path, model='r'):
        with open(local_path, model) as f:
            content = f.read()
            return content

    @classmethod
    def file_get_contents_chunk(cls, local_path, chunk_size):
        with open(local_path, "rb") as f:
            while True:
                content = f.read(chunk_size)
                if content:
                    yield content
                else:
                    break
