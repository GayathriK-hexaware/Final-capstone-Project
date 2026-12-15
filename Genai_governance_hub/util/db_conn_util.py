import pyodbc
from pymongo import MongoClient
from pymongo.database import Database
from util.property_util import PropertyUtil


class DBConnUtil:
    _sql_conn: pyodbc.Connection | None = None
    _mongo_client: MongoClient | None = None

    @staticmethod
    def get_sql_connection(config_path: str = "config.ini") -> pyodbc.Connection:
        if DBConnUtil._sql_conn is None:
            conn_str = PropertyUtil.get_sql_connection_string(config_path)
            DBConnUtil._sql_conn = pyodbc.connect(conn_str)
        return DBConnUtil._sql_conn

    @staticmethod
    def get_mongo_database(config_path: str = "config.ini") -> Database:
        uri, db_name = PropertyUtil.get_mongo_settings(config_path)
        if DBConnUtil._mongo_client is None:
            DBConnUtil._mongo_client = MongoClient(uri, serverSelectionTimeoutMS=3000)
        return DBConnUtil._mongo_client[db_name]
