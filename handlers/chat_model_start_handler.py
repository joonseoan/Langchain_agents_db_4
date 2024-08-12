# To use it as a log instead of verbose
from langchain.callbacks.base import BaseCallbackHandler

# Message box in terminal
#  pip install pyboxen
from pyboxen import boxen

# Test boxen
# must use print to show `boxen`
# print(
#   boxen("TEXT HERE!!", title="Human", color="yellow")
# )

# [IMPORTANT] implements `boxen`
def boxen_print(*args, **kwargs):
  print(boxen(*args, **kwargs))


# with multiple messages in a box
# boxen_print("abc", "def", title="Human", color="red")


# Next Friday. Please understand the log and order of process.

class ChatModelStartHandler(BaseCallbackHandler):
  """
    `messages` parameter: it is a list of a list like
    [
      [SystemMessage(content='You can access to a SQLite database tables.
      \nThe database has tables: \nusers\naddresses\nproducts\ncarts\norders\norder_products.
      Please, do not make any pre assumptions about what tables exist or what columns exist.
      Instead, use `describe_tables` function'), HumanMessage(content='How many orders are there?
      Write the results to an html report.'), AIMessage(content='I have generated the report. 
      You can download it from the following link: [orders_report.html](sandbox:/orders_report.html)'),
      HumanMessage(content='Repeat the exact same process for users and write the results to 
      an html report'), AIMessage(content='', additional_kwargs={'function_call': {'name': 'describe_tables', 
      'arguments': '{"table_names":["users"]}'}}), FunctionMessage(content='CREATE TABLE users (\n    
      id INTEGER PRIMARY KEY,\n    name TEXT,\n    email TEXT UNIQUE,\n    password TEXT\n    )',
       name='describe_tables'), AIMessage(content='', additional_kwargs={'function_call': 
       {'name': 'run_sqlite_query', 'arguments': '{"query":"SELECT COUNT(*) AS total_users 
       FROM users"}'}}), FunctionMessage(content='[[2000]]',
       name='run_sqlite_query')]]

       We are going to have one list of messages because we have absolutely no batching messages
       inside of our application now. if we decided to implement batching on our own projects outside
       of a small set of circumstances. So for this simple callback handler example, we are going to
       assume that there is a single list of messages inside of here.'
  """
  
  # Please note. Please delete all html files generated before testing.
  def on_chat_model_start(self, serialized, messages, **kwargs):
    print('\n\n\n\n=========== Sending Messages ===========\n\n')
  
    for message in messages[0]:
      if message.type == 'system':
        boxen_print(message.content, title=message.type, color="yellow")
      elif message.type == 'human':
        boxen_print(message.content, title=message.type, color="green")
      # There is a little  bit of gotcha here. ChatGPT can request to run functions,
      # and as far as LangChain is concerned, a request to run a function is still an AI message.
      # but we want to print up messages from ChatGPT that are requesting to run a function
      # slightly different than messages from ChatGPT that are trying to show us some text

      # where we have an AI message that is trying to run a function. We are going to pull off
      # the function call object, kind of the arguments
      elif message.type == 'ai' and 'function_call' in message.additional_kwargs:
        call = message.additional_kwargs['function_call']
        boxen_print(
          f'Running tool {call["name"]} with args {call["arguments"]}',
          title=message.type,
          color='cyan',
        )
      
      # ChatGPT is just trying to show us some content
      elif message.type == 'ai':
        boxen_print(message.content, title=message.type, color='blue')

      # This is a result base function call. We are sending back the result of a function_call
      # to ChatGPT. It will have message type of 'function'
      elif message.type == 'function':
        boxen_print(message.content, title=message.type, color='purple')

      # When LangChain adds a new message
      else:
        boxen_print(message.content, title=message.type)