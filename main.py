from schema import prune_schema, get_schema_structure, schema_to_compact_string
from prompts import FEW_SHOT_EXAMPLES
import numpy as np
from numpy.linalg import norm
from generate import embed_texts, retrieve_few_shots, chat


def main():
    query =  """For each country, identify the top-spending customer. Then, for only these top customers, determine their "loyalty" by calculating the average number of days between each of their consecutive purchases."""
    questions = [ex["question"] for ex in FEW_SHOT_EXAMPLES]
    embeddings = embed_texts(questions)
    top_examples = retrieve_few_shots(query, embeddings, 5)
    schema, fks = get_schema_structure("chinook.db")
    pruned, pruned_fks = prune_schema(schema, fks, "total revenue by customer")
    final_schema = schema_to_compact_string(pruned, pruned_fks)
    print(final_schema)
    print(chat(query, final_schema, top_examples))

if __name__ == '__main__':
    main()