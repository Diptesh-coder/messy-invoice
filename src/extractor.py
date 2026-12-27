import os
import json
from anthropic import Anthropic
from src.schemas import ExtractedRecord

client = Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

def extract_and_clean(raw_row: dict, prompt_path: str = "prompts/v1_standardizer.txt") -> tuple[ExtractedRecord, dict]:
    with open(prompt_path, "r") as f:
        system_prompt = f.read()

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        system=system_prompt,
        tools=[
            {
                "name": "record_cleaned_transaction",
                "description": "Output the standardized transaction record.",
                "input_schema": ExtractedRecord.model_json_schema(),
            }
        ],
        tool_choice={"type": "tool", "name": "record_cleaned_transaction"},
        messages=[
            {"role": "user", "content": f"Clean and standardize this raw record:\n{json.dumps(raw_row)}"}
        ],
    )

    # Extract tool input JSON
    tool_input = response.content[0].input
    validated_record = ExtractedRecord(**tool_input)

    usage = {
        "input_tokens": response.usage.input_tokens,
        "output_tokens": response.usage.output_tokens,
    }
    return validated_record, usage