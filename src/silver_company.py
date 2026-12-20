from src.utils.file_handler import read_json
from src.utils.data_transformation import explode_json


if __name__ == "__main__":
    path = "E:\\Git\\yipitdata\\assets\\landing\\company_metadata.json"

    result = read_json(path)

    print(explode_json(result))
