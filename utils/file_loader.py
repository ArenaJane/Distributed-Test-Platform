import yaml

def load_yaml(path):
    with open(path, 'r', encoding='utf-8') as stream:
        return yaml.safe_load(stream)

def write_yaml(path, data):
    with open(path, 'w', encoding='utf-8') as stream:
        yaml.dump(data, stream, default_flow_style=False)