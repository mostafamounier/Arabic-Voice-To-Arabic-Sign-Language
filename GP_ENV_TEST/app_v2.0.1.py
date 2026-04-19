# Import necessary libraries
import os

from flask import Flask, render_template, send_from_directory, jsonify
import subprocess

app = Flask(__name__)



# Define the home route
@app.route('/')
def home():
    return render_template('player_clean.html')

@app.route('/final_output/<path:filename>')
def download_file(filename):
    return send_from_directory('final_output', filename)

# Define the route to handle speech recognition and translation
@app.route('/translate', methods=['POST'])
def translate():
    # recognizer = sr.Recognizer()
    # with sr.Microphone() as source:
    #     print("Say something in Arabic:")
    #     audio = recognizer.listen(source)
    # predicted_translation = predict_translation(text)
    text = "test"
    predicted_translation = "هو يصلي"
    print("working functon")
    output_directory = "sentences"

    output_file_name = "1.txt"
    output_file_path = os.path.join(output_directory, output_file_name)

    with open(output_file_path, 'w', encoding='utf-8') as output_file:
        output_file.write(predicted_translation)
    #return jsonify({'status': 'success', 'message': 'Function executed successfully'})

    # Run the external script
    script_path = os.path.join('scripts', 'speech_to_sigml.py')
    result = subprocess.run(['python', script_path], capture_output=True, text=True)

    if result.returncode == 0:
        print("Script output:", result.stdout)
        return jsonify(
            {'status': 'success', 'message': 'Function executed successfully', 'script_output': result.stdout})
    else:
        print("Script error:", result.stderr)
        return jsonify({'status': 'error', 'message': 'Function failed', 'script_error': result.stderr}), 500

    # return render_template('player_clean.html', original_text=text, translated_text=predicted_translation)
    # try:
        #text = recognizer.recognize_google(audio, language="ar-AR")

    # except sr.UnknownValueError:
    #     return render_template('player_clean.html', error_message="Could not understand audio")
    # except sr.RequestError as e:
    #     return render_template('player_clean.html', error_message="Error with the speech recognition service; {}".format(e))

# Helper function to predict translation
# def predict_translation(input_text, max_length=128):
#     if loaded_tokenizer is not None:
#         input_encoding = loaded_tokenizer(input_text, return_tensors='pt', padding=True, truncation=True,
#                                          max_length=max_length)
#         output_ids = loaded_model.generate(**input_encoding)
#         output_text = loaded_tokenizer.batch_decode(output_ids, skip_special_tokens=True)
#         return output_text[0]
#     else:
#         return "Tokenizer not loaded successfully. Please check the directory structure and model name."

if __name__ == "__main__":
    app.run(debug=True)
