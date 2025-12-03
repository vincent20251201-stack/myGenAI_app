# Import the Python SDK
import google.generativeai as genai
# Used to securely store your API key
from google.colab import userdata

# Retrieve the API key from Colab Secrets
GOOGLE_API_KEY=userdata.get('GOOGLE_API_KEY')
genai.configure(api_key=GOOGLE_API_KEY)

print("Gemini API configured successfully.")

# Initialize the Gemini API with a specific model
gemini_model = genai.GenerativeModel('gemini-1.5-flash')

print(f"Gemini model '{gemini_model.model_name}' initialized.")

import ipywidgets as widgets
from IPython.display import display, HTML

# Create a text area for user input
input_text = widgets.Textarea(
    value='',
    placeholder='Type your question or prompt here...',
    description='Your Prompt:',
    disabled=False,
    layout=widgets.Layout(width='auto', height='100px')
)

# Create a button to trigger the API call
submit_button = widgets.Button(
    description='Generate Response',
    button_style='primary',
    tooltip='Click to get Gemini\'s response',
    icon='robot'
)

# Create an output widget to display the response and messages
output_area = widgets.Output()

# Define the function to call Gemini API and update output
def on_button_click(b):
    with output_area:
        output_area.clear_output()
        if not input_text.value.strip():
            print("Please enter a prompt.")
            return
        
        print("Generating response...")
        try:
            response = gemini_model.generate_content(input_text.value)
            display(HTML(f"<b>Gemini's Response:</b><br>{response.text.replace('\n', '<br>')}"))
        except Exception as e:
            print(f"An error occurred: {e}")

# Link the button to the function
submit_button.on_click(on_button_click)

# Display the widgets
display(input_text, submit_button, output_area)
