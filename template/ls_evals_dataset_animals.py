from dotenv import load_dotenv
from langsmith import Client

load_dotenv()

examples = [
    {
        "inputs": {"question": "What is the largest mammal?"},
        "outputs": {"answer": "The blue whale"},
        "metadata": {"source": "Wikipedia"}
    },
    {
        "inputs": {"question": "What the mammals and birds have in common?"},
        "outputs": {"answer": "They are both warm-blooded"},
        "metadata": {"source": "Wikipedia"}
    },
    {
        "inputs": {"question": "What are reptiles known for?"},
        "outputs": {"answer": "Having scales"},
        "metadata": {"source": "Wikipedia"}
    },
    {
        "inputs": {"question": "What's the main characteristic of amphibians?"},
        "outputs": {"answer": "They live both in water and on land"},
        "metadata": {"source": "Wikipedia"}
    }
]

client = Client()
dataset_name = "Elementary Animal Questions"

dataset = client.create_dataset(dataset_name=dataset_name, description="Questions and answers about animal phylogenetics.")

client.create_examples(dataset_id=dataset.id, examples=examples)
