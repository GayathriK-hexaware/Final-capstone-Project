from datetime import datetime, timezone
from pymongo.collection import Collection
from util.db_conn_util import DBConnUtil


class ActivityLogDAO:
    def __init__(self, config_path: str = "config.ini") -> None:
        db = DBConnUtil.get_mongo_database(config_path)
        self._collection: Collection = db["activity_log"]

    def log_activity(
        self,
        operation_name: str,
        record_id: int | str,
        performed_by: str,
        details: dict | None = None,
    ) -> str:
        doc = {
            "operation_name": operation_name,
            "record_id": record_id,
            "performed_by": performed_by,
            "timestamp": datetime.now(timezone.utc),
            "details": details or {},
        }
        result = self._collection.insert_one(doc)
        return str(result.inserted_id)

    def find_by_record_id(self, record_id: int | str) -> list[dict]:
        cursor = self._collection.find({"record_id": record_id}).sort("timestamp", -1)
        return list(cursor)

    def find_by_date_range(self, start_dt: datetime, end_dt: datetime) -> list[dict]:
        cursor = self._collection.find(
            {"timestamp": {"$gte": start_dt, "$lte": end_dt}}
        ).sort("timestamp", -1)
        return list(cursor)

    def count_by_operation_type(self) -> list[dict]:
        pipeline = [
            {"$group": {"_id": "$operation_name", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}},
        ]
        return list(self._collection.aggregate(pipeline))

    def get_recent_logs(self, limit: int = 20) -> list[dict]:
        return list(self._collection.find().sort("timestamp", -1).limit(limit))
