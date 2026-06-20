"""
Tests for fix: inject default title into args_json_schema when missing.

Without a title, generate_model_from_args_json_schema() defaulted to 'DynamicModel'
while datamodel-code-generator defaulted to 'Model', causing a NameError at sandbox
execution time. The fix injects 'ToolArgs' at ToolCreate/ToolUpdate validation time
and aligns the helpers.py fallback to the same name.
"""

from letta.functions.helpers import generate_model_from_args_json_schema
from letta.schemas.tool import ToolCreate, ToolUpdate

MINIMAL_SOURCE = "def list_classrooms() -> str:\n    '''Return classroom summaries.'''\n    return '{}'"


class TestToolCreateInjectsTitle:
    def test_injects_title_when_missing(self):
        schema = {"type": "object", "properties": {}, "additionalProperties": False}
        tool = ToolCreate(source_code=MINIMAL_SOURCE, args_json_schema=schema)
        assert tool.args_json_schema["title"] == "ToolArgs"

    def test_preserves_existing_title(self):
        schema = {"type": "object", "title": "MyCustomTitle", "properties": {}}
        tool = ToolCreate(source_code=MINIMAL_SOURCE, args_json_schema=schema)
        assert tool.args_json_schema["title"] == "MyCustomTitle"

    def test_none_args_json_schema_unchanged(self):
        tool = ToolCreate(source_code=MINIMAL_SOURCE, args_json_schema=None)
        assert tool.args_json_schema is None

    def test_does_not_mutate_original_dict(self):
        schema = {"type": "object", "properties": {}}
        original = schema.copy()
        ToolCreate(source_code=MINIMAL_SOURCE, args_json_schema=schema)
        assert schema == original


class TestToolUpdateInjectsTitle:
    def test_injects_title_when_missing(self):
        schema = {"type": "object", "properties": {}}
        update = ToolUpdate(args_json_schema=schema)
        assert update.args_json_schema["title"] == "ToolArgs"

    def test_preserves_existing_title(self):
        schema = {"type": "object", "title": "ExistingTitle", "properties": {}}
        update = ToolUpdate(args_json_schema=schema)
        assert update.args_json_schema["title"] == "ExistingTitle"

    def test_none_args_json_schema_unchanged(self):
        update = ToolUpdate(args_json_schema=None)
        assert update.args_json_schema is None


class TestGenerateModelFromArgsJsonSchema:
    def test_uses_toolargs_as_default_class_name(self):
        schema = {"type": "object", "properties": {}}
        model = generate_model_from_args_json_schema(schema)
        assert model.__name__ == "ToolArgs"

    def test_uses_title_when_present(self):
        schema = {"type": "object", "title": "MyModel", "properties": {}}
        model = generate_model_from_args_json_schema(schema)
        assert model.__name__ == "MyModel"
