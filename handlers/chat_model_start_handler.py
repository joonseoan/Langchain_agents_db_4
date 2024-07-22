# To use it as a log instead of verbose
from langchain.callbacks.base import BaseCallbackHandler


class ChatModelStartHandler(BaseCallbackHandler):
  def on_chat_model_start(self, serialized, messages, **kwargs):
    print(messages)
