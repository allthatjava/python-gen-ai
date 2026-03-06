import tiktoken

enc = tiktoken.encoding_for_model("gpt-4o")
text = "Hey there! I am Brian"

tokens = enc.encode(text)

print("Token:",tokens)

decoded = enc.decode( [25216, 1354, 0, 357, 939, 30524])
print("Decoded", decoded)