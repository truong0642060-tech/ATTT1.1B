import csv
import json
from pathlib import Path


class EvidenceExporter:

    def __init__(self):

        self.output_dir = (
            Path(__file__).resolve().parent.parent
            / "evidence"
        )

        self.output_dir.mkdir(
            parents=True,
            exist_ok=True
        )

    def export_csv(self, filename, records):

        file_path = self.output_dir / filename
        if not records:
            file_path.write_text("", encoding="utf-8-sig")
            return file_path

        with open(
            file_path,
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=records[0].keys()
            )

            writer.writeheader()
            writer.writerows(records)

        print("Exported:", file_path.name)

        return file_path

    def export_json(self, filename, data):

        file_path = self.output_dir / filename

        with open(
            file_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                data,
                file,
                indent=4,
                ensure_ascii=False
            )

        print("Exported:", file_path.name)

        return file_path