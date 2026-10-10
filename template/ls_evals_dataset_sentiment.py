from dotenv import load_dotenv
from langsmith import Client

load_dotenv()

client = Client()

examples = [
    {
        "inputs": {"text": "I absolutely love this products."},
        "outputs": {"label": "positive"},
    },
    {
        "inputs": {"text": "This is a terrible experience."},
        "outputs": {"label": "negative"},
    },
    {
        "inputs": {"text": "Amazing quality and fast delivery."},
        "outputs": {"label": "positive"},
    },
    {
        "inputs": {"text": "I regret buying this."},
        "outputs": {"label": "negative"},
    }
]

dataset = client.create_dataset(dataset_name='sentiment-dataset')

client.create_examples(dataset_id=dataset.id, examples=examples)
