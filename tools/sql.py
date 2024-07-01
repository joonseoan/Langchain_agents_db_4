import sqlite3
from langchain.tools import Tool

# connect db
conn = sqlite3.connect("db.sqlite")

# Step 1)
# In our app, we are sending off this initial request
"""
  def run_query(query):
    logic to run a sql query

  tool = Tool.from_function(
    name="execute_a_query",
    description="run a sqlite query",
    func=run_query
  )
"""

# Step 2) 
# In LangChain, it serialized our request
# Then it sends off this serialized json format to ChatGPT
"""
  messages = [
    {"role": "user", "content":"How many open orders are there?"}
  ],
  # LangChain converts `Tool` in our app in the json format (serialized)
  # Then, ChatGPT will use this `functions` as a tool to answer the question.
  functions = [
    {
      "name": "execute_a_query",
      "description": "run a sqlite query.",
      "parameter" : {
        "type": "object",
        "properties": {
          "query": {
            "type": "string",
          },
        },
      },
    },
  ]
"""

# Step 3)
# ChatGPT Responding
"""
{
  "message": {
    "role": "assistant",
    "function_call: {
      "name": "execute_a_query",
      "arguments": {
        # This will be taken and used in `def run_query(query):` in our app above
        "query": "SELECT COUNT(*) FROM orders'"
      }
    }
  }
}
"""

# Step 4)
# Our app
"""
  # Will take query from ChatGPT above
  # and then run `run_query` function and then return the result
  # Then, we are going to get the result and send it follow-up response or follow-up chatGPT
  # Then the ChatGPT will come up with this result to us.
  def run_query(query):
    logic to run a sql query
"""

# STEP 1
def run_sqlite_query(query):
  c = conn.cursor()
  try:
    c.execute(query)
    return c.fetchall()
  except sqlite3.OperationalError as err:
    return f"The following error occurred: {err}"


run_query_tool = Tool.from_function(
  # No space in string please
  # This name is provided to ChatGPT
  name="run_sqlite_query",
  # This description is used by ChatGPT to decide when
  # to run the tool. We want to be little bit simultaneously concise
  # and tell specifically when to use a tool
  description="Run a sqlite query.",
  func=run_sqlite_query,
)
