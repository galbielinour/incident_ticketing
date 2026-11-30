import os

def required_env(name: str) -> str:
    """Mengambil environment variable, error jika kosong."""
    value = os.getenv(name)
    if value is None or not value.strip():
        raise ValueError(f"Missing required environment variable: {name}")
    return value

def get_json_path(value: object, path: str) -> object:
    """Mengambil nilai dari JSON menggunakan path bertitik (contoh: 'data.ticket_id')."""
    current = value
    for key in path.split("."):
        if not isinstance(current, dict) or key not in current:
            raise ValueError(f'JSON path "{path}" was not found in the API response')
        current = current[key]
    return current

def url_with_record_id(template: str, record_id: object, *, required: bool) -> str:
    """Mengganti placeholder {id} dengan ID asli."""
    if required and "{id}" not in template:
        raise ValueError("Template must contain an {id} placeholder")
    return template.replace("{id}", str(record_id))