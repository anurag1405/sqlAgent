import ollama
from schema import prune_schema, get_schema_structure, schema_to_compact_string
from prompts import FEW_SHOT_EXAMPLES, USER_PROMPT_TEMPLATE_DEBUG, SYSTEM_PROMPT, SYSTEM_PROMPT_DEBUG, USER_PROMPT,SYSTEM_PROMPT_COMPLEX
import numpy as np
from sqlglot import parse_one
from numpy.linalg import norm

#------validate SQL query ---------
def validate_sql(sql_query):
    """
    Validates the SQL query using sqlglot.
    Returns (True, None) if valid, or (False, error_message) if invalid.
    """
    try:
        parse_one(sql_query, read="sqlite")
        return True, None
    except Exception as e:
        return False, str(e)

#---------llm answering---------
def chat(user_question,db_schema, examples):
    model = 'llama3.2:3b'

    PROMPT = USER_PROMPT.format(
        schema = db_schema,
        top_examples = examples,
        user_question= user_question,
    )
    response = ollama.chat(model=model,
                messages = [
                    {
                        'role' : 'system',
                        'content' : SYSTEM_PROMPT
                    },
                    {
                        'role' : 'user',
                        'content' :PROMPT
                    }
                ])
    generated_sql = response['message']['content'].strip()
    is_valid, error =  validate_sql(generated_sql)

    if is_valid:
        return generated_sql
    max_retries = 5
    #----correction loop ----------
    for i in range(max_retries):
        if not is_valid:
            print(f"\n⚠️ Query failed validation. Attempting to fix (Retry {i+1})...")
            print(f"   Error: {error}")

            # Assemble the debugging prompt
            debug_prompt = USER_PROMPT_TEMPLATE_DEBUG.format(
                schema=db_schema,
                user_question=user_question,
                incorrect_sql=generated_sql,
                error_message=error
            )

            response = ollama.chat(
                model=model,
                messages=[
                    {'role': 'system', 'content': SYSTEM_PROMPT_DEBUG},
                    {'role': 'user', 'content': debug_prompt}
                ]
            )

            generated_sql = response['message']['content'].strip()
            print(f"   New attempt: {generated_sql}")
            
            is_valid, error = validate_sql(generated_sql)
            
            if is_valid:
                print("✅ Corrected query is valid!")
                return generated_sql

    print("\n❌ Failed to generate a valid query after multiple attempts.")
    return None


#----------embeding few shot examples----------
def embed_texts(texts):
    embeddings_list = []
    for text in texts:
        response = ollama.embeddings(model="nomic-embed-text", prompt=text)
        embeddings_list.append(response['embedding'])  # ✅ Correct key
    return np.array(embeddings_list)

#-----------retrevive top k few shot ---------
def retrieve_few_shots(user_query: str, FEW_SHOT_EMBEDDINGS, k: int = 3):
    query_response = ollama.embeddings(model="nomic-embed-text", prompt=user_query)
    query_emb = np.array(query_response["embedding"])  # ✅ Correct key

    sims = []
    for i, emb in enumerate(FEW_SHOT_EMBEDDINGS):
        sim = np.dot(emb, query_emb) / (norm(emb) * norm(query_emb))
        sims.append((sim, i))

    sims.sort(reverse=True, key=lambda x: x[0])
    top_examples = [FEW_SHOT_EXAMPLES[i] for _, i in sims[:k]]
    return top_examples

if __name__=='__main__':
    schema, fks = get_schema_structure("chinook.db")
    pruned, pruned_fks = prune_schema(schema, fks, "total revenue by customer")
    final_schema = schema_to_compact_string(pruned, pruned_fks)
    prompt = f"""
        Database Schema :{final_schema}

        Examples:
        Q: How many customers are there?
        A: SELECT COUNT(*) FROM customers;

        Q: Total revenue?
        A: SELECT SUM(total) FROM orders;

        Task:
        Q: List top 5 customers by revenue.
    """
    print(chat(prompt))
    query = "top 10 customers by revenue"
    questions = [ex["question"] for ex in FEW_SHOT_EXAMPLES]
    embeddings = embed_texts(questions)
    top_examples = retrieve_few_shots(query, embeddings, 5)

    if not top_examples:
        print("⚠️ No matching examples found.")
    else:
        print("✅ Top Few-Shot Examples:")
        for ex in top_examples:
            print(f"Q: {ex['question']}\nSQL: {ex['sql']}\n")


