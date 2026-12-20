

# Run the pipeline
```bash
cd your_folder
your_folder > git clone ...
cd ./yipitdata
py -m src.main
```

# Run unit tests
```bash
coverage run --source=src -m unittest discover
```

## Export coverage

```bash
coverage html
```