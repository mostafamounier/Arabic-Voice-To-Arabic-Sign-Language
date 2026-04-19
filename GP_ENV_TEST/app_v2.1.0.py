import os
import sys
import subprocess
import speech_recognition as sr
from flask import Flask, render_template, send_from_directory, jsonify, request
from transformers import MarianMTModel, MarianTokenizer
from nltk.tokenize import word_tokenize
import nltk

# Download the required NLTK data
nltk.download('punkt')

app = Flask(__name__)

# Load pretrained model and tokenizer
model_directory = r'E:\model'  # Use forward slash in the directory path
loaded_model = MarianMTModel.from_pretrained(model_directory)
loaded_tokenizer = MarianTokenizer.from_pretrained(model_directory)

@app.route('/')
def home():
    return render_template('player_clean.html')

@app.route('/final_output/<path:filename>')
def download_file(filename):
    return send_from_directory('final_output', filename)

def recognize_speech_from_mic(recognizer, microphone):
    if not isinstance(recognizer, sr.Recognizer):
        raise TypeError("`recognizer` must be `Recognizer` instance")
    if not isinstance(microphone, sr.Microphone):
        raise TypeError("`microphone` must be `Microphone` instance")

    with microphone as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        print("Listening for speech...")
        try:
            audio = recognizer.listen(source, timeout=5)
        except sr.WaitTimeoutError:
            return {"success": False, "error": "Listening timed out while waiting for phrase to start"}

    response = {"success": True, "error": None, "transcription": None}

    try:
        response["transcription"] = recognizer.recognize_google(audio, language="ar-SA")
    except sr.RequestError:
        response["success"] = False
        response["error"] = "API unavailable"
    except sr.UnknownValueError:
        response["error"] = "Unable to recognize speech"

    return response

@app.route('/translate', methods=['POST'])
def translate():
    sentences_directory = r"E:\avatar\GP_ENV_TEST\sentences"
    sigml_directory = r"E:\avatar\GP_ENV_TEST\sigml_data"
    output_directory = r"E:\avatar\GP_ENV_TEST\final_output"
    input_file_name = "1.txt"
    output_file_name = "1.txt"

    input_file_path = os.path.join(sentences_directory, input_file_name)
    output_file_path = os.path.join(output_directory, output_file_name)

    recognizer = sr.Recognizer()
    microphone = sr.Microphone()

    response = recognize_speech_from_mic(recognizer, microphone)

    if not response["success"]:
        print(f"Recognition error: {response['error']}")
        return render_template('index.html', error_message=response["error"])
    if response["transcription"] is None:
        print("No transcription found")
        return render_template('index.html', error_message="I didn't catch that. What did you say?")

    text = response["transcription"]
    print("You said:", text)

    predicted_translation = predict_translation(text)
    print(predicted_translation)

    with open(input_file_path, 'w', encoding='utf-8') as input_file:
        input_file.write(predicted_translation)

    # Process the sentences file and generate final output
    if not os.path.isfile(input_file_path):
        raise FileNotFoundError(f"The file {input_file_path} does not exist.")

    with open(input_file_path, 'r', encoding='utf-8') as file:
        text = file.read()

    tokens = word_tokenize(text)

    sigml_contents = []

    for token in tokens:
        sigml_file_path = os.path.join(sigml_directory, f"{token}.sigml")
        if os.path.isfile(sigml_file_path):
            with open(sigml_file_path, 'r', encoding='utf-8') as sigml_file:
                sigml_content = sigml_file.read()
                sigml_contents.append(sigml_content)
        else:
            print(f"Warning: The file {sigml_file_path} does not exist.")

    def remove_sigml_tags(content):
        if content.startswith('<sigml>') and content.endswith('</sigml>'):
            return content[len('<sigml>'):-len('</sigml>')].strip()
        return content

    sigml_contents = [remove_sigml_tags(content) for content in sigml_contents]

    if not os.path.exists(output_directory):
        os.makedirs(output_directory)

    with open(output_file_path, 'w', encoding='utf-8') as output_file:
        output_file.write("<sigml>\n")
        for content in sigml_contents:
            output_file.write(content + "\n")
        output_file.write("</sigml>")

    # Run the external script
    script_path = os.path.join('E:\\avatar\\GP_ENV_TEST\\scripts', 'speech_to_sigml.py')
    result = subprocess.run([sys.executable, script_path], capture_output=True, text=True)

    if result.returncode == 0:
        print("Script output:", result.stdout)
        return jsonify({'success': True, 'text': text})
    else:
        print("Script error:", result.stderr)
        return jsonify({'status': 'error', 'message': 'Function failed', 'script_error': result.stderr}), 500

def predict_translation(input_text, max_length=128):
    if loaded_tokenizer is not None:
        input_encoding = loaded_tokenizer(input_text, return_tensors='pt', padding=True, truncation=True, max_length=max_length)
        output_ids = loaded_model.generate(**input_encoding)
        output_text = loaded_tokenizer.batch_decode(output_ids, skip_special_tokens=True)
        return output_text[0]
    else:
        return "Tokenizer not loaded successfully. Please check the directory structure and model name."

# Separate script to test microphone
def test_microphone():
    recognizer = sr.Recognizer()
    microphone = sr.Microphone()

    with microphone as source:
        print("Adjusting for ambient noise...")
        recognizer.adjust_for_ambient_noise(source)
        print("Listening...")
        audio = recognizer.listen(source)

    try:
        print("Recognizing...")
        text = recognizer.recognize_google(audio)
        print(f"You said: {text}")
    except sr.RequestError:
        print("API unavailable")
    except sr.UnknownValueError:
        print("Unable to recognize speech")

if __name__ == "__main__":
    app.run(debug=True)
