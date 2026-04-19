from flask import Flask, render_template, request, send_from_directory
import speech_recognition as sr
from transformers import MarianMTModel, MarianTokenizer

app = Flask(__name__)

# Load pretrained model and tokenizer
model_directory = 'E:/iv'  # Use forward slash in the directory path
loaded_model = MarianMTModel.from_pretrained(model_directory)

# Try loading the tokenizer
try:
    loaded_tokenizer = MarianTokenizer.from_pretrained(model_directory)
except Exception as e:
    print("Error loading tokenizer: {}".format(e))
    loaded_tokenizer = None

# Define the home route
@app.route('/')
def home():
    return render_template('index.html')

# Define the route for downloading a file
@app.route('/download/<filename>')
def download_file(filename):
    return send_from_directory(directory='final_output', path=filename)

# Define the route to handle speech recognition and translation
@app.route('/translate', methods=['POST'])
def translate():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("Say something in Arabic:")
        audio = recognizer.listen(source)

    try:
        text = recognizer.recognize_google(audio, language="ar-AR")
        predicted_translation = predict_translation(text)
        return render_template('index.html', original_text=text, translated_text=predicted_translation)
    except sr.UnknownValueError:
        return render_template('index.html', error_message="Could not understand audio")
    except sr.RequestError as e:
        return render_template('index.html', error_message="Error with the speech recognition service; {}".format(e))

# Helper function to predict translation
def predict_translation(input_text, max_length=128):
    if loaded_tokenizer is not None:
        input_encoding = loaded_tokenizer(input_text, return_tensors='pt', padding=True, truncation=True,
                                          max_length=max_length)
        output_ids = loaded_model.generate(**input_encoding)
        output_text = loaded_tokenizer.batch_decode(output_ids, skip_special_tokens=True)
        return output_text[0]
    else:
        return "Tokenizer not loaded successfully. Please check the directory structure and model name."

if __name__ == "__main__":
    app.run(debug=True)
