import os
from nltk.tokenize import word_tokenize
import nltk

# Download the required NLTK data
nltk.download('punkt')

# Define the directories and file names
sentences_directory = "sentences"
sigml_directory = "sigml_data"
output_directory = "final_output"
input_file_name = "1.txt"
output_file_name = "1.txt"

input_file_path = os.path.join(sentences_directory, input_file_name)
output_file_path = os.path.join(output_directory, output_file_name)

# Create the output directory if it doesn't exist
if not os.path.exists(output_directory):
    os.makedirs(output_directory)

# Check if the input file exists
if not os.path.isfile(input_file_path):
    raise FileNotFoundError(f"The file {input_file_path} does not exist.")

# Read the content of the input file with UTF-8 encoding
with open(input_file_path, 'r', encoding='utf-8') as file:
    text = file.read()

# Tokenize the text
tokens = word_tokenize(text)

# Initialize a list to store the contents of the .sigml files
sigml_contents = []

# Search for matching .sigml files and read their contents
for token in tokens:
    sigml_file_path = os.path.join(sigml_directory, f"{token}.sigml")
    if os.path.isfile(sigml_file_path):
        with open(sigml_file_path, 'r', encoding='utf-8') as sigml_file:
            sigml_content = sigml_file.read()
            sigml_contents.append(sigml_content)
    else:
        print(f"Warning: The file {sigml_file_path} does not exist.")

# Remove <sigml> and </sigml> tags from each element in the list
def remove_sigml_tags(content):
    if content.startswith('<sigml>') and content.endswith('</sigml>'):
        return content[len('<sigml>'):-len('</sigml>')].strip()
    return content

sigml_contents = [remove_sigml_tags(content) for content in sigml_contents]

# Create and write to the output file
with open(output_file_path, 'w', encoding='utf-8') as output_file:
    output_file.write("<sigml>\n")
    for content in sigml_contents:
        output_file.write(content + "\n")
    output_file.write("</sigml>")

print(f"Output written to {output_file_path}")
