import streamlit as st
import pandas as pd
import asyncio
import os
import mysql.connector
from mysql.connector import pooling
from ollama import ChatResponse
import ollama

# Load the product dataset
#PRODUCTS_FILE = "products.csv"
#products_df = pd.read_csv(PRODUCTS_FILE)

# MySQL connection configuration (environment variables recommended)
MYSQL_CONFIG = {
    'host': os.getenv('MYSQL_HOST', 'localhost'),
    'port': int(os.getenv('MYSQL_PORT', 3306)),
    'user': os.getenv('MYSQL_USER', 'root'),
    'password': os.getenv('MYSQL_PASSWORD', ''),
    'database': os.getenv('MYSQL_DATABASE', 'products_db')
}

# Simple connection pool for efficiency
_pool = None
def get_pool():
    global _pool
    if _pool is None:
        _pool = pooling.MySQLConnectionPool(pool_name="mypool", pool_size=5, **MYSQL_CONFIG)
    return _pool


# Define the query function
def mysql_crud(action: str, table: str, data: dict = None, where: dict = None, columns: list = None, limit: int = None) -> str:
    """Perform a CRUD operation on a MySQL table using a connection pool.

    Parameters:
      action: one of 'create', 'read', 'update', 'delete'
      table: table name
      data: dict of column->value (used for create/update)
      where: dict of column->value for WHERE clause (required for update/delete; optional for read)
      columns: list of columns to return for read (defaults to '*')
      limit: integer limit for reads

    Returns:
      String summary or matched rows as a table.
    """
    try:
        pool = get_pool()
        conn = pool.get_connection()
        cur = conn.cursor()

        # Basic validation
        if not table:
            return "Table name is required."

        def build_where_clause(w):
            if not w:
                return ("", [])
            parts = []
            vals = []
            for k, v in w.items():
                parts.append(f"{k} = %s")
                vals.append(v)
            return (" WHERE " + " AND ".join(parts), vals)

        if action == 'create':
            if not data:
                return "Data is required for create."
            cols = ", ".join(data.keys())
            placeholders = ", ".join(["%s"] * len(data))
            q = f"INSERT INTO {table} ({cols}) VALUES ({placeholders})"
            cur.execute(q, list(data.values()))
            conn.commit()
            affected = cur.rowcount
            cur.close(); conn.close()
            return f"Inserted {affected} row(s)."

        elif action == 'read':
            sel = ", ".join(columns) if columns else "*"
            where_clause, params = build_where_clause(where)
            q = f"SELECT {sel} FROM {table}{where_clause}"
            if limit:
                q += f" LIMIT {int(limit)}"
            cur.execute(q, params)
            rows = cur.fetchall()
            cols = [desc[0] for desc in cur.description] if cur.description else []
            cur.close(); conn.close()
            if not rows:
                return "No matching records found."
            df = pd.DataFrame(rows, columns=cols)
            return df.to_string(index=False)

        elif action == 'update':
            if not data or not where:
                return "Both data and where are required for update."
            set_parts = ", ".join([f"{k} = %s" for k in data.keys()])
            where_clause, where_vals = build_where_clause(where)
            q = f"UPDATE {table} SET {set_parts}{where_clause}"
            params = list(data.values()) + where_vals
            cur.execute(q, params)
            conn.commit()
            affected = cur.rowcount
            cur.close(); conn.close()
            return f"Updated {affected} row(s)."

        elif action == 'delete':
            if not where:
                return "Where clause is required for delete to prevent full-table removal."
            where_clause, params = build_where_clause(where)
            q = f"DELETE FROM {table}{where_clause}"
            cur.execute(q, params)
            conn.commit()
            affected = cur.rowcount
            cur.close(); conn.close()
            return f"Deleted {affected} row(s)."

        else:
            cur.close(); conn.close()
            return f"Unsupported action '{action}'."

    except mysql.connector.Error as e:
        return f"MySQL error: {e}"
    except Exception as e:
        return f"Error performing CRUD operation: {e}"
# Define a tool for querying products
mysql_crud_tool = {
    'type': 'function',
    'function': {
        'name': 'mysql_crud',
        'description': 'Perform CRUD operations against a MySQL database (actions: create, read, update, delete).',
        'parameters': {
            'type': 'object',
            'required': ['action', 'table'],
            'properties': {
                'action': {
                    'type': 'string',
                    'description': "One of 'create','read','update','delete'.",
                },
                'table': {
                    'type': 'string',
                    'description': 'Table name to operate on (e.g., products).'
                },
                'data': {
                    'type': 'object',
                    'description': 'Column-value map for insert/update operations.'
                },
                'where': {
                    'type': 'object',
                    'description': 'Column-value map used for WHERE clauses.'
                },
                'columns': {
                    'type': 'array',
                    'items': {'type': 'string'},
                    'description': 'Columns to return for read.'
                },
                'limit': {
                    'type': 'integer',
                    'description': 'Limit number of rows returned for read.'
                }
            }
        }
    }
}

# Define the Streamlit app
st.title("Interactive Product Query")

# Chat log container
if "log" not in st.session_state:
    st.session_state.log = []

# User input prompt
user_prompt = st.text_input("Enter your prompt:")

if st.button("Submit"):
    if user_prompt:
        # Add the user prompt to the log
        st.session_state.log.append(f"User: {user_prompt}")

        # Define system role for Ollama
        system_role = ("Translate into English first. Use mysql_crud if function calling is needed."
               " Use these column names: product_id,product_name,category,price,stock,description. For reads use 'where' map; for 'like' include SQL wildcards in the value.")


        async def process_prompt():
            client = ollama.AsyncClient()

            # Send user prompt to the model
            response: ChatResponse = await client.chat(
                'llama3.1',
                messages=[{'role': 'system', 'content': system_role},
                          {'role': 'user', 'content': user_prompt}],
                tools=[mysql_crud_tool]
            )

            # Check if the model requested a function call
            if response.message.tool_calls:
                for tool in response.message.tool_calls:
                    function_name = tool.function.name
                    arguments = tool.function.arguments or {}

                    if function_name == "mysql_crud":
                        # Call the MySQL CRUD function
                        crud_result = mysql_crud(**arguments)

                        # Send the query result back to the model for a natural reply
                        followup_response: ChatResponse = await client.chat(
                            'llama3.1',
                            messages=[
                                {'role': 'system', 'content': 'Rephrase the result in bullets in a friendly conversational tone.'},
                                {'role': 'user', 'content': crud_result},
                            ]
                        )
                        return followup_response.message.content, crud_result
            else:
                # No tool call requested, return the raw response
                return response.message.content, None


        # Run the async function
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        final_response, raw_data = loop.run_until_complete(process_prompt())

        # Add the assistant response to the log
        st.session_state.log.append(f"Assistant: {final_response}")

        # Display the assistant's response
        st.markdown("### Assistant Response:")
        st.write(final_response)

        # Optionally show raw data if available
        if raw_data:
            st.markdown("### Query Results (Raw Data):")
            st.code(raw_data)
    else:
        st.warning("Please enter a prompt.")

# Display the chat log
st.markdown("### Chat Log:")
for log_entry in st.session_state.log:
    st.write(log_entry)
