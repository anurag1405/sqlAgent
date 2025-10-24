import sqlite3
import re
from collections import deque

def get_schema_structure(db_path):
    schema = {}
    foreign_keys = []
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        # Get list of tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = [row[0] for row in cursor.fetchall()]

        for table_name in tables:
            if table_name.startswith("sqlite_"):
                continue

            # --- Get columns ---
            cursor.execute(f"PRAGMA table_info({table_name});")
            columns = cursor.fetchall()
            col_defs = []
            for col in columns:
                col_name = col[1]
                col_type = (col[2] or "").lower()
                is_pk = col[5] == 1

                # Simplify SQL types
                if "int" in col_type:
                    simple_type = "int"
                elif "char" in col_type or "text" in col_type:
                    simple_type = "text"
                elif "real" in col_type or "float" in col_type or "doub" in col_type:
                    simple_type = "real"
                else:
                    simple_type = "blob"

                col_defs.append({
                    "name": col_name,
                    "type": simple_type,
                    "pk": is_pk
                })
            schema[table_name] = col_defs

            # --- Get foreign keys ---
            cursor.execute(f"PRAGMA foreign_key_list({table_name});")
            fks = cursor.fetchall()
            for fk in fks:
                foreign_keys.append({
                    "from_table": table_name,
                    "from_col": fk[3],
                    "to_table": fk[2],
                    "to_col": fk[4]
                })

    return schema, foreign_keys


def schema_to_compact_string(schema, foreign_keys):
    lines = []
    for table, cols in schema.items():
        col_strs = [
            f"{c['name']}{'*' if c['pk'] else ''}:{c['type']}"
            for c in cols
        ]
        lines.append(f"{table}({', '.join(col_strs)});")

    for fk in foreign_keys:
        lines.append(
            f"fk({fk['from_table']}.{fk['from_col']} -> {fk['to_table']}.{fk['to_col']});"
        )

    return " ".join(lines)


def prune_schema(schema, foreign_keys, user_query):
    # Step 1: extract keywords from user query
    keywords = set(re.findall(r"\w+", user_query.lower()))

    # Step 2: find relevant tables by name or column match
    relevant_tables = set()
    for table, cols in schema.items():
        if table.lower() in keywords:
            relevant_tables.add(table)
            continue
        for col in cols:
            if col['name'].lower() in keywords:
                relevant_tables.add(table)
                break

    # Step 3: BFS traverse foreign key graph to pull in connected tables
    graph = {}
    for fk in foreign_keys:
        graph.setdefault(fk['from_table'], set()).add(fk['to_table'])
        graph.setdefault(fk['to_table'], set()).add(fk['from_table'])

    queue = deque(relevant_tables)
    visited = set(relevant_tables)
    max_hops = 1  # limit expansion depth to avoid pulling the whole schema

    hops = {t: 0 for t in relevant_tables}

    while queue:
        t = queue.popleft()
        if t not in graph:
            continue
        for neighbor in graph[t]:
            if neighbor not in visited and hops[t] < max_hops:
                visited.add(neighbor)
                hops[neighbor] = hops[t] + 1
                queue.append(neighbor)

    # Step 4: build pruned schema
    pruned_schema = {t: schema[t] for t in visited}
    pruned_fks = [fk for fk in foreign_keys
                  if fk['from_table'] in visited and fk['to_table'] in visited]

    return pruned_schema, pruned_fks

if __name__ == '__main__':
    schema, fks = get_schema_structure("chinook.db")
    pruned, pruned_fks = prune_schema(schema, fks, "total revenue by customer")
    print(schema_to_compact_string(pruned, pruned_fks))
