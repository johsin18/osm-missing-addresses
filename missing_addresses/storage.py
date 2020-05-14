import os
import stat
from datetime import datetime


class Storage:
    @staticmethod
    def open(file_path_name: str, mode: str):
        return open(file_path_name, mode, encoding='utf-8')

    @staticmethod
    def modified_time(file_path_name: str):
        file_stat: os.stat_result = os.stat(file_path_name)
        return datetime.fromtimestamp(file_stat[stat.ST_MTIME])

    @staticmethod
    def exists(file_path_name: str):
        return os.path.isfile(file_path_name)

    @staticmethod
    def ensure_deleted(file_path_name: str):
        if Storage.exists(file_path_name):
            os.remove(file_path_name)

    @staticmethod
    def separator() -> str:
        return os.sep
