from typing import Any
from pydantic import BaseModel, model_validator
from src.utils.html_sanitize import clean_str


class BaseSanitizeModel(BaseModel):
    """
    Sanitize top-level fields before validation.
    """

    @model_validator(mode="before")
    @classmethod
    def _sanitize_before(cls, values: dict) -> Any:
        if not isinstance(values, dict):
            return values

        fields = getattr(cls, "model_fields", {})

        out = {}
        for key, raw_value in values.items():
            field_info = fields.get(key)
            if field_info is not None:
                extra = getattr(field_info, "extra", {}) or {}
                if extra.get("sanitize") is False:
                    out[key] = raw_value
                    continue

            if isinstance(raw_value, str):
                out[key] = clean_str(raw_value)
            else:
                out[key] = raw_value

        return out
