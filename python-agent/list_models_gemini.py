"""Print the Gemini models your key can use, to pick a value for GEMINI_MODEL."""
from gemini_common import make_client

for model in make_client().models.list():
    if "generateContent" in (model.supported_actions or []):
        print(model.name.removeprefix("models/"))
