from transformers import pipeline

class SummarizeTool:
    def __init__(self):
        model_name = "HuggingFaceH4/zephyr-7b-beta"
        self.generator = pipeline("text-generation", model=model_name)

    def run(self, transcript):
        prompt = f"Summarize this call:\n{transcript}"
        output = self.generator(prompt, max_new_tokens=200)
        return output[0]["generated_text"]