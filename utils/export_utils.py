from typing import List, Dict, Any, Optional
from datetime import datetime
from io import StringIO, BytesIO
import csv
from urllib.parse import quote

from fastapi.responses import Response


def export_to_csv(
    data: List[Dict[str, Any]],
    fieldnames: Optional[List[str]] = None,
    filename_prefix: str = "export",
    datetime_format: str = "%Y-%m-%d %H:%M:%S"
) -> Response:
    if not data:
        return Response(
            content="无数据可导出",
            media_type="text/plain",
            charset="utf-8"
        )

    if fieldnames is None:
        fieldnames = list(data[0].keys())

    export_data = []
    for item in data:
        row = {}
        for key in fieldnames:
            value = item.get(key, "")
            if isinstance(value, datetime):
                value = value.strftime(datetime_format)
            elif not isinstance(value, str):
                value = str(value)
            row[key] = value
        export_data.append(row)

    output = StringIO()
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(export_data)
    csv_bytes = output.getvalue().encode("utf-8-sig")

    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    filename = f"{filename_prefix}_{timestamp}.csv"
    encoded_filename = quote(filename)

    return Response(
        content=csv_bytes,
        media_type="application/octet-stream",
        headers={
            "Content-Disposition": f"attachment; filename*=UTF-8''{encoded_filename}",
            "Content-Length": str(len(csv_bytes)),
        }
    )
